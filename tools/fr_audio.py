"""Generate the read-aloud audio for fr.html into audio/fr/ (run from the repo root).

Needs edge-tts and ffmpeg. One mp3 per card, plus all.mp3 with everything in page order.
"""
import asyncio
import html
import os
import re
import subprocess
import tempfile

import edge_tts

EN, ZH = 'en-US-AvaMultilingualNeural', 'zh-CN-XiaoxiaoNeural'
OUT = os.path.join('audio', 'fr')
SR = 24000


def text_of(fragment):
    return ' '.join(html.unescape(re.sub(r'<[^>]+>', ' ', fragment)).split())


def spoken(fragment):
    """English template text with the [placeholders] read naturally."""
    t = text_of(fragment).replace('[', '').replace(']', '')
    t = re.sub(r':\s*e\.g\.,', ', for example,', t).replace(' / ', ' or ')
    return re.sub(r'\s+([.,?])', r'\1', t)


def segments(page):
    boxes = re.findall(r'<div class="en-box">(.*?)</div>', page, re.S)
    assert len(boxes) == 11, len(boxes)
    zh_t = ['母题一，解释原因。', '母题二，比较两派或两个人。', '母题三，评价功过。', '母题四，历史遗产与影响。']
    for i in range(4):
        yield f't{i + 1}', [(ZH, zh_t[i]), (EN, spoken(boxes[i]))]
    yield 'timeline', [(ZH, '法国大革命六步时间线。第一步，一七八九年，三级会议和网球场宣誓。第二步，一七八九年七月，攻占巴士底狱，发表人权宣言。'
                            '第三步，一七九三年，处决路易十六夫妇。第四步，一七九三到一七九四年，罗伯斯庇尔恐怖统治。'
                            '第五步，一七九五到一七九九年，督政府。第六步，一七九九年，拿破仑夺权，结束革命。'),
                       (EN, 'The Estates-General and the Tennis Court Oath. The storming of the Bastille and the Declaration of the Rights of Man. '
                            'The execution of Louis the Sixteenth and Marie Antoinette. The Reign of Terror. The Directory. Napoleon takes power.')]
    heads = re.findall(r'<strong>(\d\..*?)</strong>(.*?)<div class="en-box">', page, re.S)
    assert len(heads) == 7, len(heads)
    for i, (head, note) in enumerate(heads):
        zh = re.sub(r'（[A-Za-z][^）]*）', '', text_of(head)[2:]).strip(' ：') + '。' + text_of(note).replace('+', '，').replace('vs.', '对') + '。'
        yield f'q{i + 1}', [(ZH, zh.replace('&', '和').replace('vs.', '对')), (EN, spoken(boxes[4 + i]))]
    fixes = [('为什么公开处决？不要写为了娱乐。', 'As a political warning to deter enemies and show citizens held power.'),
             ('税收和饥饿的正确拼写。', 'High taxes. Hungry.'),
             ('马拉创办的《人民之友》报。', "L'Ami du peuple. The Friend of the People. Founded by Marat."),
             ('出身贫困家庭，和处决。', 'Born into a poor family. Executed.')]
    for i, (zh, en) in enumerate(fixes):
        yield f'fix{i + 1}', [(ZH, zh), (EN, en)]
    words = re.findall(r'data-ans="([a-z]+)"', page)
    assert len(words) == 5, words
    for i, w in enumerate(words):
        yield f's{i + 1}', [(EN, w.capitalize() + '.'), (EN, w.capitalize() + '.')]
    yield 'ex', [(EN, 'Question A. Why did the Reign of Terror happen, and how did it end?'),
                 (EN, 'Question B. Was Robespierre a hero or a villain of the French Revolution? Explain with examples.')]


def silence(path, sec):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'lavfi', '-i', f'anullsrc=r={SR}:cl=mono', '-t', str(sec), '-b:a', '48k', path], check=True)


def join(files, dst, tmp):
    lst = os.path.join(tmp, 'list.txt')
    with open(lst, 'w', encoding='utf-8') as f:
        f.writelines(f"file '{os.path.abspath(p).replace(os.sep, '/')}'\n" for p in files)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'concat', '-safe', '0', '-i', lst, '-ar', str(SR), '-ac', '1', '-b:a', '96k', dst], check=True)


async def speak(voice, text, path):
    for attempt in range(6):
        try:
            await edge_tts.Communicate(text, voice).save(path)
            return
        except Exception:
            await asyncio.sleep(1.5 * (attempt + 1))
    raise SystemExit('TTS failed: ' + text)


async def main():
    page = open('fr.html', encoding='utf-8').read()
    os.makedirs(OUT, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        short, long_ = os.path.join(tmp, 'short.mp3'), os.path.join(tmp, 'long.mp3')
        silence(short, 0.8)
        silence(long_, 1.8)
        done = []
        for name, parts in segments(page):
            files = []
            for k, (voice, text) in enumerate(parts):
                p = os.path.join(tmp, f'{name}-{k}.mp3')
                await speak(voice, text, p)
                files += [p, short]
            dst = os.path.join(OUT, name + '.mp3')
            join(files[:-1], dst, tmp)
            done += [dst, long_]
            print(name, ' | '.join(t for _, t in parts))
        join(done[:-1], os.path.join(OUT, 'all.mp3'), tmp)


asyncio.run(main())
