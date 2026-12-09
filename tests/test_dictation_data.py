"""Local dictation storage and conservative corrections; no UI, mic, apps or model calls."""
from pathlib import Path
import os
import shutil
import subprocess
import unittest
from unittest.mock import patch

from tests import run_swift

ROOT = Path(__file__).resolve().parents[1]


def run_node(script):
    """Number formatting follows the locale; the fixtures expect the English strings, so pin it for node."""
    env = {**os.environ, 'LANG': 'en_US.UTF-8', 'LC_ALL': 'en_US.UTF-8'}
    return subprocess.run(['node'], input=script, text=True, capture_output=True, env=env)


class DictationDataTests(unittest.TestCase):
    def test_private_bounded_history_stats_and_dictionary(self):
        source = (ROOT / 'Acar.swift').read_text()
        store = source[source.index('enum DictationData {'):source.index('enum Prefs {')]
        swift = r'''import AppKit
struct Prefs {
    static let path = FileManager.default.temporaryDirectory.appendingPathComponent(UUID().uuidString).path + "/settings.json"
    static var d: [String: Any] = ["dictateHistory": true]
    static func bool(_ k: String) -> Bool { d[k] as? Bool ?? false }
    static func set(_ k: String, _ v: Any) -> Bool { d[k] = v; return true }
}
''' + store + r'''
defer { try? FileManager.default.removeItem(atPath: (Prefs.path as NSString).deletingLastPathComponent) }
precondition(DictationData.word("Serhat"))
precondition(DictationData.word("Serhat") && DictationData.words == ["Serhat"])
precondition(DictationData.word("Acar", replacing: "Serhat") && DictationData.words == ["Acar"])
precondition(!DictationData.word("\n") && !DictationData.word("bad\nword") && !DictationData.word(String(repeating:"a", count:81)))
precondition(DictationData.record("Three final words", raw: "um Three final words", app: "Example", seconds: 1))
let row = DictationData.archive.history[0]
precondition(row.raw == "um Three final words" && row.app == "Example" && row.text == "Three final words")
let attr = try! FileManager.default.attributesOfItem(atPath: DictationData.path)
precondition((attr[.posixPermissions] as! NSNumber).intValue == 0o600)
let folder = try! FileManager.default.attributesOfItem(atPath: (Prefs.path as NSString).deletingLastPathComponent)
precondition((folder[.posixPermissions] as! NSNumber).intValue == 0o700)
let decoded = try! JSONDecoder().decode(DictationData.Archive.self, from: Data(contentsOf: URL(fileURLWithPath: DictationData.path)))
precondition(decoded.history.count == 1 && decoded.words == 3 && decoded.todayWords == 3)
Prefs.set("dictateHistory", false)
precondition(DictationData.record("No stored text", raw: "No stored text", app: "Private", seconds: 1))
precondition(DictationData.archive.history.count == 1 && DictationData.archive.words == 6 && DictationData.archive.sessions == 2)
DictationData.archive.history = []; precondition(DictationData.save())
precondition(DictationData.archive.words == 6)
DictationData.archive.day = "2000-01-01"
precondition((DictationData.state()["stats"] as! [String: Int])["today"] == 0)
precondition(DictationData.record("New day", raw: "New day", app: "Example", seconds: 0))
precondition(DictationData.archive.todayWords == 2 && DictationData.archive.words == 8)
let recent = DictationData.Entry(id:"new", timestamp:Date().timeIntervalSince1970, app:"A", text:"B", raw:nil)
let expired = DictationData.Entry(id:"old", timestamp:Date().timeIntervalSince1970 - 31 * 86400, app:"A", text:"B", raw:nil)
DictationData.archive.history = [expired] + Array(repeating:recent, count:501)
DictationData.prune()
precondition(DictationData.archive.history.count == 500 && !DictationData.archive.history.contains { $0.id == "old" })
precondition(DictationData.save())
// A failed write must leave the previous in-memory totals intact.
let count = DictationData.archive.words
try! FileManager.default.removeItem(atPath: (Prefs.path as NSString).deletingLastPathComponent)
try! Data().write(to: URL(fileURLWithPath: (Prefs.path as NSString).deletingLastPathComponent))
precondition(!DictationData.record("failure", raw:"failure", app:"A", seconds:0))
precondition(DictationData.archive.words == count)
print("private dictation data ok")
'''
        self.assertIn('private dictation data ok', run_swift(self, swift))

    def test_corrections_are_single_words_and_reject_rewrites(self):
        source = (ROOT / 'Acar.swift').read_text()
        store = source[source.index('enum DictationData {'):source.index('enum Prefs {')]
        swift = r'''import AppKit
struct Prefs {
    static var path = "/tmp/unused-acar-dictation-test/settings.json"
    static var d: [String: Any] = [:]
    static func bool(_ k: String) -> Bool { false }
    static func set(_ k: String, _ v: Any) -> Bool { true }
}
''' + store + r'''
let serhat = DictationData.correction("Hello Serat.", "Hello Serhat.")
precondition(serhat?.heard == "Serat" && serhat?.word == "Serhat")
precondition(DictationData.correction("open acar", "open Acar")?.word == "Acar")
precondition(DictationData.correction("Hi Andree", "Hi André")?.word == "André")
precondition(DictationData.correction("I went their", "I went there") == nil)   // an everyday word is no name to learn
let sarda = DictationData.correction("Can you make sure Sarda does that?", "Can you make sure Serhat does that?")
precondition(sarda?.heard == "Sarda" && sarda?.word == "Serhat", "sound-alike fix")
let two = DictationData.correction("You make sure start to does that.", "You make sure Serhat does that.")
precondition(two?.heard == "start to" && two?.word == "Serhat", "two heard words, one name")
let three = DictationData.correction("Can you ask some of you to do that?", "Can you ask Semva to do that?")
precondition(three?.heard == "some of you" && three?.word == "Semva", "three heard words, one name")
precondition(DictationData.correction("ask some of b to", "ask Semva to")?.word == "Semva", "garbled three words")
precondition(DictationData.correction("Can you ask somebody to do that?", "Can you ask Semva to do that?")?.heard == "somebody", "a real word that sounds like the name")
precondition(DictationData.correction("send it to the team", "send it Tuesday") == nil, "several words that don't sound alike")
precondition(DictationData.correction("Ship it Friday.", "Ship it Monday.") == nil, "a new idea")
precondition(DictationData.correction("ask Sarda now", "ask Serhat there now") == nil, "one word became two")
precondition(DictationData.sound("Serhat") == "srt" && DictationData.sound("start to") == "strt" && DictationData.sound("André") == "amtr")
var keys = DictationData.Replay("make sure start to does")
for (code, typed, option) in [(123, "", true), (51, "", true), (51, "", true)] { precondition(keys.key(code, typed, option: option, control: false, command: false)) }
for c in "Serhat " { precondition(keys.key(0, String(c), option: false, control: false, command: false)) }
precondition(keys.text == "make sure Serhat does", keys.text)
precondition(DictationData.correction("make sure start to does", keys.text)?.heard == "start to", "replayed fix")
var ends = DictationData.Replay("hi")
precondition(!ends.key(36, "\r", option: false, control: false, command: false), "Return")
precondition(!ends.key(9, "v", option: false, control: false, command: true), "⌘V")
precondition(!ends.key(126, "\u{F700}", option: false, control: false, command: false), "up arrow")
precondition(ends.key(51, "", option: false, control: false, command: false) && ends.key(4, "h", option: false, control: true, command: false) && !ends.key(51, "", option: false, control: false, command: false), "deleting past the dictated words")
for text in ["Hello", "Hello Serat. again", "Changed everything.", "Hello 123.", "Hello Serat.", "Hi Serhat."] {
    precondition(DictationData.correction("Hello Serat.", text) == nil, text)
}
print("correction bounds ok")
'''
        self.assertIn('correction bounds ok', run_swift(self, swift))

    def test_learned_fix_swaps_the_heard_word_until_forgotten(self):
        source = (ROOT / 'Acar.swift').read_text()
        store = source[source.index('enum DictationData {'):source.index('enum Prefs {')]
        swift = r'''import AppKit
struct Prefs {
    static var path = "/tmp/unused-acar-dictation-test/settings.json"
    static var d: [String: Any] = [:]
    static func bool(_ k: String) -> Bool { false }
    static func set(_ k: String, _ v: Any) -> Bool { d[k] = v; return true }
}
''' + store + r'''
precondition(DictationData.word("Serhat") && DictationData.fix("Serat", "Serhat"), "saved fix")
precondition(DictationData.fixed("serat met Serat's friend, not Seratak.") == "Serhat met Serhat's friend, not Seratak.", "whole-word swap")
precondition(DictationData.word("cache") && DictationData.fix("cash", "cache"), "real heard word kept for hints")
precondition(DictationData.fixed("cash it") == "cash it", "real word swapped")   // only cleanup, with context, may change it
precondition(!DictationData.fix("Bob", "Robert"), "non-dictionary fix")   // only a dictionary word gets a fix
precondition(DictationData.word("vexlar") && DictationData.fix("vexlor", "vexlar"), "lowercase fix")
precondition(DictationData.fixed("Vexlor then vexlor.") == "Vexlar then vexlar.", "capital kept")
precondition(DictationData.word("Vexlar", replacing: "vexlar") && DictationData.fixes["vexlor"] == "Vexlar", "edit retargets")
precondition(DictationData.forget("Serhat") && DictationData.fixes["serat"] == nil && !DictationData.words.contains("Serhat"), "forget")
precondition(DictationData.fixed("Serat") == "Serat", "forgotten swap")
print("learned fixes ok")
'''
        self.assertIn('learned fixes ok', run_swift(self, swift))
        self.assertIn('let value = DictationData.fixed(heard)', source)   # every insert path goes through insertDictation
        self.assertIn('DictationData.fix(fix.heard, word)', source)
        self.assertEqual(source.count('DictationData.forget('), 2)   # Undo and Settings remove both drop the fix

    def test_dictionary_reaches_cleanup_and_keeps_saved_rules(self):
        import acar
        with patch.object(acar, 'pref', return_value=['Serhat', 'Acar', None, 'bad\nword']), \
             patch.object(acar, 'relevant_rules', return_value='Spell my name Serhat.'):
            request = acar.dictate_request('say Serat')
            self.assertIn('["Serhat", "Acar"]', request)
            self.assertIn('Spell my name Serhat.', request)
            self.assertNotIn('bad', request)
            self.assertEqual(acar.dictate_result('say Serat', '<cleaned>Say Serhat.</cleaned>', {'Serat': 'Serhat'}), 'Say Serhat.')

    def test_cleanup_gets_sound_alike_hints_and_may_write_the_name(self):
        import acar
        prefs = {'dictateWords': ['Serhat'], 'dictateFixes': {'some veto': 'Serhat', 'old': 'Gone'}}
        with patch.object(acar, 'pref', side_effect=lambda k, d=None: prefs.get(k, d)), \
             patch.object(acar, 'relevant_rules', return_value=''):
            self.assertEqual(acar.dictate_hints('Can you make sure Sarda does that?', ['Serhat']), {'Sarda': 'Serhat'})
            self.assertEqual(acar.dictate_hints('You make sure some veto that.', ['Serhat']), {'some veto': 'Serhat'})   # a learned heard form
            self.assertEqual(acar.dictate_hints('Serhat sorted it', ['Serhat']), {})   # already said right
            self.assertEqual(acar.dictate_hints('Hi there', ['Serhat']), {})
            self.assertEqual(acar.dictate_hints('Can you ask some of you to do that?', ['Semva']).get('some of you'), 'Semva')
            text = 'You make sure start to does that.'
            request = acar.dictate_spellings(text)
            self.assertIn('"start": "Serhat"', request)
            hints = acar.dictate_hints(text, ['Serhat'])
            self.assertEqual(acar.dictate_result(text, '<cleaned>You make sure Serhat does that.</cleaned>', hints), 'You make sure Serhat does that.')
            ordinary = 'Send the update to him this afternoon please.'
            changed = '<cleaned>Send the update to Serhat this afternoon please.</cleaned>'
            self.assertEqual(acar.dictate_result(ordinary, changed, {}), ordinary)
            self.assertEqual(acar.dictate_result(ordinary, changed, {'him': 'Serhat'}),
                             'Send the update to Serhat this afternoon please.')
        self.assertEqual((acar.dictate_sound('Serhat'), acar.dictate_sound('start to'), acar.dictate_sound('André')), ('srt', 'strt', 'amtr'))   # same as DictationData.sound

    def test_correction_window_is_scoped_and_secure_before_read(self):
        source = (ROOT / 'Acar.swift').read_text()
        monitor = source[source.index('    func prepareDictation('):source.index('    func stopDictationCleanup(')]
        for guard in ['addingTimeInterval(20)', 'dictateID == id', '!engine.isRunning', '!busy',
                      'frontmostApplication == target.app', 'CFEqual(focused, target.focus)',
                      'current.hasPrefix(prefix)', 'current.hasSuffix(suffix)', 'timer.invalidate()']:
            self.assertIn(guard, monitor)
        self.assertLess(monitor.index('kAXSecureTextFieldSubrole'), monitor.index('target.value'))
        poll = monitor[monitor.index('Timer.scheduledTimer'):]
        self.assertLess(poll.index('kAXSecureTextFieldSubrole'), poll.index('target.value'))
        # Keys are read only where the field can't be: in the dictated app, never under secure input, for 20 s, then the monitor goes.
        self.assertLess(monitor.index('kAXSecureTextFieldSubrole'), monitor.index('replayEdits(value'))
        replay = source[source.index('    func replayEdits('):source.index('    func stopReplay()')]
        for guard in ['dictateID != id', 'frontmostApplication != app', 'IsSecureEventInputEnabled() ? "secure input"', 'guard why == nil',
                      'withTimeInterval: 20', 'stopReplay()']:
            self.assertIn(guard, replay)
        self.assertIn('NSEvent.removeMonitor(editKeys)', source[source.index('    func stopReplay()'):])
        capture = source[source.index('    static func capture('):source.index('    var caret:')]
        self.assertLess(capture.index('kAXSecureTextFieldSubrole'), capture.index('kAXValueAttribute'))
        start = source.index('    func captureDictationSelection(')
        session = source[start:source.index('    func start()', start)]
        self.assertIn('onSecure: { secureField = true }', session)
        self.assertLess(session.index('if secureField'), session.index('dictateSelectionPending = false', session.index('if secureField')))
        self.assertIn('hush(); js("dictated"', session)
        self.assertIn('guard let selected else', session)
        self.assertIn('dictateSelection = selected', session)
        self.assertNotIn('selected.text.count <= 6000', session)
        self.assertIn('if AXIsProcessTrusted() {', session)   # no text field: keep listening, the words go to History
        self.assertLess(session.index('dictateSelectionPending = false'), session.index('guard let selected else'))
        self.assertIn('dictationTargetApp = voicePermissionTarget ?? NSWorkspace.shared.frontmostApplication', session)
        self.assertIn('if retry { finishDictation() }', session)
        finish = source[source.index('    func finishDictation()'):source.index('    func recordDictationEvent(')]
        self.assertIn('captureDictationSelection(retry: true)', finish)
        self.assertIn('!dictateSelectionRetried', finish)
        self.assertIn('NSWorkspace.shared.frontmostApplication == app', finish)
        self.assertLess(finish.index('dictateSelectionRetried = true'), finish.index('captureDictationSelection(retry: true)'))
        self.assertLess(finish.index('captureDictationSelection(retry: true)'), finish.index('let spoken ='))
        start = source[source.index('    func start(dictate: Bool, quiet: Bool = false)'):source.index('    func heard(')]
        self.assertLess(start.index('let micless = needs.contains(where:'), start.index('captureDictationSelection()'))
        self.assertIn('let typeOnly = micless && !dictate && ', start)   # dictation never takes the no-voice typed path
        gate = start[start.index('        if micless && !typeOnly {'):start.index('captureDictationSelection()')]
        self.assertIn('voicePermissions(needs, dictate: dictate, quiet: quiet); return\n        }', gate)
        self.assertIn('dictate ? ["accessibility"] : []', start)
        self.assertIn('voicePermissions(needs, dictate: dictate, quiet: quiet)', start)


@unittest.skipUnless(shutil.which('node'), 'Node UI logic check')
class DictationUIDataTests(unittest.TestCase):
    def test_dictionary_and_history_actions_use_text_and_search_raw(self):
        page = (ROOT / 'ui/settings.html').read_text()
        code = page[page.index('  const svg = d =>'):page.index("  $('agentsnav').onclick")]
        script = r'''const assert = (x, m) => { if (!x) throw Error(m); };
class Element {
  constructor() { this.children = []; this.value = ''; this.style = {}; }
  append(...x) { this.children.push(...x); }
  replaceChildren(...x) { this.children = x; }
  setAttribute() {}
}
const ids = new Map(), $ = id => { if (!ids.has(id)) ids.set(id, new Element()); return ids.get(id); };
const document = {createElement: () => new Element()}, posts = [];
const post = m => posts.push(m);
let action;
const showNotice = (text, label, run) => { action = run; };
''' + code + r'''
dictations = {words:['<Serhat>'], history:[{id:'1',timestamp:1,app:'Editor',text:'Final <text>',raw:'Raw Serat'},{id:'2',timestamp:2,app:'Chat',text:'Other text'}], stats:{today:2, words:9, minutes:1, sessions:2}};
paintDictation();
assert([$('dstoday'), $('dsall'), $('dssaved'), $('dssavedunit'), $('dssessions')].map(e => String(e.textContent)).join() === '2,9,1,minutes,2', 'stats absent');
dictations.stats = {today: 0, words: 12345, minutes: 90, sessions: 1}; paintDictation();
assert($('dsall').textContent === '12,345' && $('dssaved').textContent === '1.5' && $('dssavedunit').textContent === 'hours', 'stats not formatted for long use');
const word = $('dictationwords').children[0];
assert(word.children[0].value === '<Serhat>', 'dictionary did not preserve literal text');
assert(word.children[1].hidden === true, 'save icon showed before an edit');
word.children[0].value = 'Serhat'; word.children[0].oninput(); assert(word.children[1].hidden === false, 'save icon hidden after an edit');
word.onsubmit({preventDefault(){}});
assert(posts.at(-1).word === 'Serhat' && posts.at(-1).old === '<Serhat>', 'edit lost original word');
word.children[2].onclick(); assert(posts.at(-1).do === 'dictationWordDelete', 'remove not wired');
$('dictationsearch').value = 'raw serat'; $('dictationsearch').oninput();
assert($('dictationhistory').children.length === 1, 'raw transcript not searchable');
let row = $('dictationhistory').children[0];
assert(row.children[0].children[1].textContent === 'Final <text>', 'history text did not stay literal');
row.children[1].onclick(); assert(posts.at(-1).do === 'copy' && posts.at(-1).text === 'Final <text>', 'copy not wired');
row.children[2].onclick(); assert(posts.at(-1).do === 'dictationDelete' && posts.at(-1).id === '1', 'delete lost row id');
$('dictationsearch').value = 'chat'; $('dictationsearch').oninput();
assert($('dictationhistory').children.length === 1, 'app not searchable');
const count = posts.length; $('dictationclear').onclick();
assert(posts.length === count, 'clear all did not wait for click');
action(); assert(posts.at(-1).do === 'dictationClear', 'clear all not wired');
$('dictationword').value = 'New'; $('dictationadd').onsubmit({preventDefault(){}});
assert(posts.at(-1).word === 'New' && $('dictationword').value === '', 'add not wired');
dictations = {words: [], history: [], stats: {}}; $('dictationsearch').value = ''; paintDictation();
assert($('dictationwords').hidden && $('dictationnote').textContent.startsWith('No words yet'), 'empty dictionary not a quiet line');
assert($('dictationhistory').children.length === 1 && $('dictationhistory').children[0].className === 'empty', 'empty history not a quiet line');
'''
        result = run_node(script)
        self.assertEqual(result.returncode, 0, result.stderr)

    def test_learned_toast_undo_posts_and_disables_its_button(self):
        page = (ROOT / 'ui/ui.html').read_text()
        method = page[page.index('    learned(word)'):page.index('    line(l)')]
        script = r'''let label, sent, button;
const pill = (state, text) => { label = text; return {append: (...args) => { button = args[1]; }}; }, fit = () => {};
const document = {createElement: () => ({})};
const post = message => { sent = message; };
const T = s => s;   // the page's translator: this harness runs the English source without i18n
const ui = {''' + method + r'''};
ui.learned('Serhat'); button.onclick();
if (label !== "Learned “Serhat”" || !button.disabled || !sent.learnedUndo) throw Error('learned undo failed');
'''
        result = run_node(script)
        self.assertEqual(result.returncode, 0, result.stderr)


if __name__ == '__main__':
    unittest.main()
