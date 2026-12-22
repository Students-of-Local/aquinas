"""Check clip selection against synthetic captions. No network or model."""
from contextlib import redirect_stderr, redirect_stdout
import io
import json
from pathlib import Path
import random
import re
import sys
import unittest
from unittest import mock

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
import yt


def video(name, seconds):
    return dict(id=name, title=name, url='https://www.youtube.com/watch?v=' + name,
                channel='example', duration=seconds, short=False, live_status=None)


def transcript(name, *cues):
    return dict(id=name, kind='manual', label='English',
                cues=[dict(start=t, end=e, text=text) for t, e, text in cues])


class Teaching(unittest.TestCase):
    def run_scan(self, *args):
        out = io.StringIO()
        with mock.patch.object(yt.shutil, 'which', return_value='unused'), redirect_stdout(out):
            rc = yt.main(['scan', 'intro', '--terms', 'precision,recall', '--json', *args])
        self.assertEqual(rc, 0)
        return json.loads(out.getvalue())

    def test_clip_can_beat_a_long_lecture_and_show_its_real_coverage(self):
        long = video('longlecture', 12700)
        short = video('shortlesson', 400)
        hidden = video('no_captions', 180)
        def captions(name, lang):
            if name == hidden['id']:
                raise yt.YTError('nocaptions', 'missing')
            end = 71 if name == long['id'] else 32
            return transcript(name, (10, 12, 'precision'), (30, end, 'recall'))
        with mock.patch.object(yt, 'search', return_value=[long, hidden, short]), \
             mock.patch.object(yt, 'get_info', return_value=({}, None)), \
             mock.patch.object(yt, 'get_transcript', side_effect=captions):
            default = self.run_scan()
            self.assertEqual(default['ranked'], self.run_scan('--max-minutes', '90')['ranked'])
            self.assertEqual(default['dropped'], [dict(id=long['id'], title=long['title'], why='over 90 min')])
            self.assertEqual(default['ranked'][0]['coverage'], 1)
            first, second, last = self.run_scan('--clip-minutes', '1')['ranked']
        self.assertEqual((first['id'], first['coverage']), (short['id'], 1))
        self.assertEqual((second['id'], second['coverage']), (long['id'], .5))
        self.assertEqual(len(second['not_heard']), 1)
        self.assertEqual(last['error_kind'], 'nocaptions')

    def test_explicit_cap_checks_the_whole_video_before_caption_requests(self):
        at, over = video('inside', 120), video('outside', 121)
        with mock.patch.object(yt, 'search', return_value=[over, at]), \
             mock.patch.object(yt, 'get_info', return_value=({}, None)) as info, \
             mock.patch.object(yt, 'get_transcript', return_value=transcript('inside', (8, 9, 'recall'))) as captions:
            result = self.run_scan('--max-minutes', '2')
        self.assertEqual([row['id'] for row in result['ranked']], ['inside'])
        self.assertEqual([row['id'] for row in result['dropped']], ['outside'])
        info.assert_called_once_with('inside')
        captions.assert_called_once_with('inside', 'en')

    def test_clip_never_credits_a_partial_phrase_or_a_hit_at_its_end(self):
        tr = transcript('testlecture', (0, 2, 'precision'), (58, 59, 'false'),
                        (59, 60.2, 'negative'), (60, 62, 'recall'))
        got = yt.best_clip(tr, ['precision', 'false negative', 'recall'], 60, 60)
        self.assertEqual(got['hits'], {'precision': 1})
        self.assertNotIn('negative', got['preview'])
        self.assertIsNone(yt.best_clip(tr, ['recall'], 60, 60))
        overlapping = transcript('testlecture', (10, 64, 'false'), (30, 33, 'negative'))
        self.assertIsNone(yt.best_clip(overlapping, ['false negative'], 60, 60))
        self.assertIsNone(yt.best_clip(transcript('empty'), ['recall'], 60, None))

    def test_last_fractional_cue_and_complete_phrase(self):
        tr = transcript('testlecture', (117, 118, 'false'), (118.1, 120.8, 'negative'))
        for duration in (None, 120.8):
            clip = yt.best_clip(tr, ['false negative'], 60, duration)
            self.assertEqual(clip['hits'], {'false negative': 1})
            self.assertEqual(clip['distinct'], 1)
            self.assertLessEqual(clip['length'], 60)
            self.assertEqual(clip['end'], 120.8)
        self.assertIsNone(yt.best_clip(tr, ['false negative'], 60, 120.6))

    def test_best_clip_matches_exhaustive_search_for_whole_cues(self):
        rng = random.Random(31)
        terms = ['alpha', 'beta', 'gamma']
        for _ in range(90):
            cues = [(s + .1, s + rng.uniform(.5, 7), rng.choice(terms)) for s in rng.sample(range(90), 12)]
            got = yt.best_clip(transcript('testlecture', *sorted(cues)), terms, 16, 90)
            expected = max(len({word for s, e, word in cues if i <= s and e <= i + 16}) for i in range(75))
            self.assertEqual(got['distinct'] if got else 0, expected)
            if got:
                self.assertLessEqual(got['end'], 90)
                self.assertLessEqual(got['end'] - got['start'], 16)

    def test_short_live_and_repeated_rate_limit(self):
        videos = [video(str(i), 7000) for i in range(5)]
        videos[0]['short'] = True
        videos[1]['live_status'] = 'is_live'
        with mock.patch.object(yt, 'search', return_value=videos), \
             mock.patch.object(yt, 'get_info', side_effect=yt.YTError('ratelimit', 'wait')) as info:
            out = self.run_scan('--clip-minutes', '2')
        self.assertEqual([row['why'] for row in out['dropped']], ['short', 'live'])
        self.assertEqual(info.call_count, 2)
        self.assertIn('stopped early', out['stopped'])

    def test_invalid_limits_do_no_search(self):
        with mock.patch.object(yt, 'search') as search, redirect_stderr(io.StringIO()):
            for flags in [('0',), ('-1',), ('nan',), ('2', '--max-minutes', '30')]:
                with self.assertRaises(SystemExit) as err:
                    self.run_scan('--clip-minutes', *flags)
                self.assertEqual(err.exception.code, 2)
            search.assert_not_called()

    def test_explicit_max_cannot_disable_the_cap(self):
        with mock.patch.object(yt, 'search', return_value=[]) as search, redirect_stderr(io.StringIO()):
            for value in ('nan', 'inf', '0', '-0.5'):
                with self.subTest(value=value), self.assertRaises(SystemExit) as err:
                    self.run_scan('--max-minutes', value)
                self.assertEqual(err.exception.code, 2)
            search.assert_not_called()

    def test_teaching_route_and_worked_budget(self):
        for doc in ['SKILL.md', 'skills/aquinas/SKILL.md']:
            paths = re.findall(r'from the repository root, open `([^`]+)`', (ROOT / doc).read_text(), re.I)
            self.assertEqual(paths, ['references/teach-with-media.md'])
            self.assertTrue((ROOT / paths[0]).is_file())
        for doc in ['skills/teach/SKILL.md', 'skills/video/SKILL.md', 'skills/find-media/SKILL.md']:
            page = ROOT / doc
            links = re.findall(r'\[teach with media\]\(([^)]+)\)', page.read_text())
            self.assertEqual([(page.parent / link).resolve() for link in links], [ROOT / 'references/teach-with-media.md'])
        guide = (ROOT / 'references/teach-with-media.md').read_text()
        minutes = [int(x) for x in re.findall(r'^- (\d+) min ', guide, re.M)]
        self.assertEqual(sum(minutes), 30)
        self.assertGreaterEqual(len(minutes), 4)
        for check in ('false alarms', 'misses', 'new case', 'links only', 'normal speed'):
            self.assertIn(check, guide.lower())
