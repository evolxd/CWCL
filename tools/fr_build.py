# -*- coding: utf-8 -*-
"""Build fr.html (French Revolution exam review, English + simple Chinese) and its audio.

Run from the repo root:  python tools/fr_build.py
Needs edge-tts and ffmpeg. Audio goes to audio/fr/<id>-zh.mp3 and <id>-en.mp3.
"""
import asyncio
import html
import json
import os
import shutil
import subprocess
import tempfile

import edge_tts

EN, ZH = 'en-US-AvaMultilingualNeural', 'zh-CN-XiaoxiaoNeural'
OUT = os.path.join('audio', 'fr')
SR = 24000
VERSION = '20261216'

# id, English, Chinese meaning (simple)
WORDS = [
    ('w1', 'revolution', '革命：老百姓起来，把旧的管理办法推翻'),
    ('w2', 'monarchy', '君主制：国王说了算'),
    ('w3', 'estate', '等级：法国人被分成三个等级'),
    ('w4', 'clergy', '教士：教会里的人，第一等级'),
    ('w5', 'nobility', '贵族：有钱有地位的人，第二等级'),
    ('w6', 'taxes', '税：老百姓要交给国家的钱'),
    ('w7', 'famine', '饥荒：很多人没饭吃'),
    ('w8', 'Enlightenment', '启蒙运动：鼓励大家动脑思考、追求自由平等'),
    ('w9', 'rights', '权利：每个人应该得到的东西'),
    ('w10', 'constitution', '宪法：国家最重要的法律，国王也要遵守'),
    ('w11', 'declaration', '宣言：正式向大家宣布的文件'),
    ('w12', 'republic', '共和国：没有国王的国家'),
    ('w13', 'moderate', '温和派：想慢慢改'),
    ('w14', 'radical', '激进派：想马上大改，手段很强硬'),
    ('w15', 'executed', '被处决：被判死刑杀掉'),
    ('w16', 'guillotine', '断头台：砍头用的机器'),
    ('w17', 'terror', '恐怖：让人非常害怕'),
    ('w18', 'dictator', '独裁者：一个人说了算，别人不能反对'),
    ('w19', 'Directory', '督政府：恐怖统治之后的新政府'),
    ('w20', 'legacy', '遗产、影响：一件事给后人留下的东西'),
]

# id, year, English, Chinese
TIMELINE = [
    ('l1', '1789年5到6月', 'In 1789, the king called the Estates-General because France was in debt. The Third Estate formed the National Assembly and swore the Tennis Court Oath to write a constitution.',
     '国王欠了很多钱，只好开三级会议。第三等级自己成立了国民议会，在网球场发誓：不写出宪法，绝不解散。'),
    ('l2', '1789年7到8月', 'People in Paris stormed the Bastille prison. Then the Assembly issued the Declaration of the Rights of Man and of the Citizen.',
     '巴黎人攻下了巴士底监狱，去拿火药。后来国民议会发表了《人权宣言》。'),
    ('l3', '1789年10月', 'Women marched to Versailles because bread was so scarce. They forced the royal family to move back to Paris.',
     '面包不够吃，很多妇女走路去凡尔赛宫抗议，逼国王一家搬回巴黎。'),
    ('l4', '1792到1793年', 'France became a republic. The radical Jacobins pushed to execute King Louis the Sixteenth, and he and Queen Marie Antoinette were guillotined in 1793.',
     '法国变成了没有国王的共和国。激进的雅各宾派主张处死国王。1793年，国王路易十六和王后都上了断头台。'),
    ('l5', '1793到1794年', 'Robespierre led the Reign of Terror. About 37,000 people were executed. In 1794 he was guillotined himself.',
     '罗伯斯庇尔搞恐怖统治，大约三万七千人被处决。1794年，他自己也上了断头台。'),
    ('l6', '1795到1799年', 'The Directory gave power to wealthy people and France was unstable. In 1799, Napoleon seized power.',
     '督政府只照顾有钱人，国家很乱。1799年，拿破仑夺取了政权。'),
]

# id, title, plain Chinese, English sentence, key words
POINTS = [
    ('p1', '三个等级很不公平', '教士和贵族人很少，却几乎不交税。普通老百姓占百分之九十八，大部分税都是他们交。',
     'The system was unfair because the First and Second Estates paid almost no taxes, while the Third Estate, about 98 percent of the people, carried the tax burden.',
     'First Estate · Second Estate · Third Estate · taxes'),
    ('p2', '没钱又没粮', '打仗花钱多，王室又乱花钱，庄稼还收成不好。国家没钱，面包很贵，很多人挨饿。',
     'Expensive wars, royal overspending and bad harvests left France bankrupt and many families starving.',
     'wars · overspending · bad harvests · starving'),
    ('p3', '启蒙思想', '伏尔泰、卢梭、孟德斯鸠这些思想家认为：国王的权力应该受限制，人应该有自由和权利。',
     'Enlightenment thinkers questioned the Divine Right of Kings and argued for freedom, rights and equality.',
     'Enlightenment · Divine Right of Kings · equality'),
    ('p4', '《人权宣言》', '它说男性公民有言论和信仰自由，法律面前人人平等。可是女性没有政治权利。',
     'The Declaration of the Rights of Man protected basic freedoms and legal equality, but it left women out of political rights.',
     'Declaration · freedom · legal equality · women'),
    ('p5', '两派：温和和激进', '吉伦特派想慢慢改。雅各宾派很激进，靠穷苦的城市工人支持，把国王处死了。',
     'The Girondists were moderate, but the Jacobins were radical. With the support of the sans-culottes, they had the king executed.',
     'Girondists · Jacobins · sans-culottes'),
    ('p6', '外国打进来', '奥地利和普鲁士想帮法国国王，派兵打法国。大家很害怕有内奸，激进派就用很严厉的办法。',
     'When Austria and Prussia invaded, fear of enemies and traitors helped radical leaders justify extreme measures.',
     'Austria · Prussia · invasion · traitors'),
    ('p7', '为什么公开处决', '在大家面前处决，是为了警告敌人。断头台又快，对所有人都一样。',
     'Executions were public as a political warning to enemies. The guillotine was seen as fast and equal for everyone.',
     'political warning · guillotine · equal'),
    ('p8', '怎么评价罗伯斯庇尔', '好的方面：推行公制单位、办学校、加强军队。坏的方面：搞恐怖统治，变成独裁者。',
     'Although Robespierre supported the metric system, new schools and a stronger army, his Reign of Terror made him a dictator.',
     'metric system · schools · army · dictator'),
    ('p9', '督政府为什么失败', '只让有钱人掌权，穷人得不到好处，官员贪污。大家希望有人来管好国家，就欢迎拿破仑。',
     'The Directory failed because it favoured wealthy property owners, ignored the poor and was corrupt, so many people welcomed Napoleon.',
     'Directory · wealthy · corrupt · Napoleon'),
    ('p10', '最大的影响', '结束了法国贵族的特权，把人权、平等、民主的想法传到了欧洲和全世界。',
     'The greatest legacy of the French Revolution was ending feudal privileges and spreading ideas of rights, equality and democracy.',
     'legacy · rights · equality · democracy'),
]

# id, question type, Chinese how-to, English frame shown, English spoken
FRAMES = [
    ('f1', '问原因：Why did ... happen?', '看到 Why 就用它：填事件，再填两个原因。',
     '[Event] happened mainly because of [reason 1] and [reason 2], which pushed people to demand change.',
     'Something happened mainly because of reason one and reason two, which pushed people to demand change.'),
    ('f2', '比较两边：Compare A and B', '看到 Compare 就用它：先说相同，再说不同。',
     'Both [A] and [B] wanted reform, but [A] was more moderate, whereas [B] used radical methods.',
     'Both A and B wanted reform, but A was more moderate, whereas B used radical methods.'),
    ('f3', '评价好坏：Hero or villain?', '先说他做的好事，再说他造成的伤害。',
     'Although [leader] improved society by [good thing], the use of [violence] harmed ordinary people.',
     'Although the leader improved society by doing a good thing, the use of violence harmed ordinary people.'),
    ('f4', '问影响：What is the legacy?', '看到 legacy 或 impact 就用它：说留下了什么想法。',
     'The greatest legacy of [event] is the spread of [idea], showing that ordinary citizens can challenge unfair power.',
     'The greatest legacy of the event is the spread of an idea, showing that ordinary citizens can challenge unfair power.'),
]

# id, wrong, right, Chinese explanation, English spoken
FIXES = [
    ('x1', 'For entertainment（为了娱乐）', 'As a political warning to deter enemies.', '公开处决不是为了好玩，是政治警告，用来吓住敌人。',
     'As a political warning to deter enemies.'),
    ('x2', 'high text / hurgrey', 'high taxes / hungry', '税是 taxes，不是 text。饿是 hungry。', 'High taxes. Hungry.'),
    ('x3', 'Lamidu Papal', "L'Ami du peuple", '这是马拉办的报纸，名字的意思是“人民之友”。', "L'Ami du peuple."),
    ('x4', 'Born in poor / exected', 'Born into a poor family / executed', '出身贫困要说 born into a poor family。处决是 executed。',
     'Born into a poor family. Executed.'),
]

SPELL = ['w6', 'w15', 'w16', 'w8', 'w2', 'w10', 'w14', 'w18', 'w19', 'w5']
SPELL_EXTRA = [('s11', 'hungry', '饥饿的')]

# question, Chinese, options (the first one is correct; the page shuffles them), Chinese explanation
QUIZ = [
    ('Who paid most of the taxes?', '谁交了大部分的税？', ['The Third Estate', 'The clergy', 'The nobility', 'The king'], '第三等级就是普通老百姓。'),
    ('What did the Tennis Court Oath promise?', '网球场宣誓发誓要做什么？', ['To write a constitution', 'To execute the king', 'To start a war', 'To raise taxes'], '第三等级发誓要写出宪法。'),
    ('What did people storm on July 14, 1789?', '1789年7月14日，人们攻打了哪里？', ['The Bastille', 'Versailles', 'A tennis court', 'Austria'], '是巴士底监狱。'),
    ('Why did women march to Versailles?', '妇女为什么走到凡尔赛宫？', ['Bread was scarce', 'They wanted a new queen', 'Schools were closed', 'Napoleon asked them'], '因为面包不够吃。'),
    ('Which idea did the Enlightenment challenge?', '启蒙运动挑战了哪个说法？', ['The Divine Right of Kings', 'Human rights', 'Equality', 'Freedom of speech'], '君权神授：国王说自己的权力是上帝给的。'),
    ('Who was left out of political rights?', '谁没有得到政治权利？', ['Women', 'Male citizens', 'Lawyers', 'Property owners'], '《人权宣言》没有给女性政治权利。'),
    ('Which group was more radical?', '哪一派更激进？', ['The Jacobins', 'The Girondists', 'The clergy', 'The nobility'], '雅各宾派激进，吉伦特派温和。'),
    ('Which countries invaded to help the French king?', '哪两个国家出兵帮法国国王？', ['Austria and Prussia', 'Canada and America', 'China and Japan', 'Spain and Brazil'], '是奥地利和普鲁士。'),
    ('Who led the Reign of Terror?', '谁领导了恐怖统治？', ['Robespierre', 'Louis XVI', 'Napoleon', 'Rousseau'], '是罗伯斯庇尔。'),
    ('Why were executions held in public?', '为什么公开处决？', ['As a political warning', 'For entertainment', 'To save money', 'To collect taxes'], '是为了警告敌人。'),
    ('Who held power under the Directory?', '督政府时期谁掌权？', ['Wealthy property owners', 'The poor', 'The king', 'Women'], '有钱、有财产的人。'),
    ('Who seized power in 1799?', '1799年谁夺取了政权？', ['Napoleon', 'Marat', 'Robespierre', 'Marie Antoinette'], '是拿破仑。'),
]

# id, question, Chinese, model answer, Chinese meaning, marking points
PRACTICE = [
    ('a1', 'Explain THREE causes of the French Revolution.', '写出法国大革命的三个原因。',
     'First, the Third Estate paid most of the taxes while the clergy and nobility had privileges. Second, wars, royal overspending and bad harvests caused bankruptcy and hunger. Finally, Enlightenment ideas inspired people to demand equality.',
     '第一，老百姓交大部分税，教士和贵族有特权。第二，打仗、王室乱花钱、粮食收成不好，国家没钱、人们挨饿。第三，启蒙思想让人们要求平等。',
     ['税不公平', '没钱、没粮', '启蒙思想']),
    ('a2', 'Why did the Reign of Terror happen, and how did it end?', '恐怖统治为什么发生？怎么结束的？',
     'The Reign of Terror happened because the Jacobin government feared foreign invasion and enemies inside France. It ended in 1794, when other leaders turned against Robespierre and sent him to the guillotine.',
     '因为雅各宾派政府害怕外国入侵和国内的敌人。1794年结束：别的领导人反对罗伯斯庇尔，把他送上了断头台。',
     ['怕外国和国内敌人', '很多人被处决', '1794年罗伯斯庇尔被处决']),
    ('a3', 'Was Robespierre a hero or a villain? Give examples.', '罗伯斯庇尔是英雄还是坏人？举例。',
     'Robespierre was both. He supported the metric system, new schools and a stronger army. However, during the Reign of Terror he became a dictator and thousands of people were executed.',
     '两面都有。他支持公制单位、新学校、更强的军队。可是在恐怖统治时，他成了独裁者，很多人被处决。',
     ['说清你的看法', '举一个好事', '举一个坏事']),
    ('a4', 'How did Napoleon rise, and what was the greatest legacy of the Revolution?', '拿破仑怎么上台的？大革命最大的影响是什么？',
     'The Directory was corrupt and unstable, so people welcomed Napoleon when he seized power in 1799. The greatest legacy of the Revolution was spreading ideas of human rights and equality.',
     '督政府贪污又不稳定，所以1799年拿破仑夺权时人们欢迎他。大革命最大的影响是把人权和平等的想法传开了。',
     ['督政府贪污、不稳', '1799年拿破仑', '人权和平等']),
]


def audio_items():
    """id -> (Chinese text, English text)."""
    items = {}
    for i, en, zh in WORDS:
        items[i] = (zh.replace('：', '。'), f'{en}. {en}.')
    for i, when, en, zh in TIMELINE:
        items[i] = (when + '。' + zh, en)
    for i, title, zh, en, _keys in POINTS:
        items[i] = (title + '。' + zh, en)
    for i, title, how, _shown, spoken in FRAMES:
        items[i] = (title.split('：')[0] + '。' + how, spoken)
    for i, _wrong, _right, zh, spoken in FIXES:
        items[i] = (zh, spoken)
    for i, en, zh in SPELL_EXTRA:
        items[i] = (zh, f'{en}. {en}.')
    for n, (q, zh, _opts, _why) in enumerate(QUIZ, 1):
        items[f'm{n}'] = (zh, q)
    for i, q, zh, ans, ans_zh, _pts in PRACTICE:
        items[i] = (ans_zh, ans)
        items[i + 'q'] = (zh, q)
    return items


def ffmpeg(*args):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', *args], check=True)


def join(files, dst, tmp):
    lst = os.path.join(tmp, 'list.txt')
    with open(lst, 'w', encoding='utf-8') as f:
        f.writelines(f"file '{os.path.abspath(p).replace(os.sep, '/')}'\n" for p in files)
    ffmpeg('-f', 'concat', '-safe', '0', '-i', lst, '-ar', str(SR), '-ac', '1', '-b:a', '64k', dst)


async def speak(sem, voice, text, path):
    async with sem:
        for attempt in range(6):
            try:
                await edge_tts.Communicate(text, voice).save(path)
                return
            except Exception:
                await asyncio.sleep(1.5 * (attempt + 1))
    raise SystemExit('TTS failed: ' + text)


async def build_audio():
    shutil.rmtree(OUT, ignore_errors=True)
    os.makedirs(OUT)
    sem = asyncio.Semaphore(5)
    jobs = []
    for key, (zh, en) in audio_items().items():
        jobs.append(speak(sem, ZH, zh, os.path.join(OUT, f'{key}-zh.mp3')))
        jobs.append(speak(sem, EN, en, os.path.join(OUT, f'{key}-en.mp3')))
    await asyncio.gather(*jobs)
    core = [row[0] for row in TIMELINE + POINTS + FRAMES]
    playlists = (('all-en', core, ('en',)), ('all-zh-en', core, ('zh', 'en')), ('all-words', [w[0] for w in WORDS], ('en', 'zh')))
    with tempfile.TemporaryDirectory() as tmp:
        gap = os.path.join(tmp, 'gap.mp3')
        ffmpeg('-f', 'lavfi', '-i', f'anullsrc=r={SR}:cl=mono', '-t', '1.2', '-b:a', '48k', gap)
        for name, ids, langs in playlists:
            files = []
            for i in ids:
                for lang in langs:
                    files += [os.path.join(OUT, f'{i}-{lang}.mp3'), gap]
            join(files, os.path.join(OUT, name + '.mp3'), tmp)


def esc(s):
    return html.escape(s, quote=True)


def say(key):
    return (f'<div class="says"><button type="button" class="say" data-a="{key}-zh">▶ 中文</button>'
            f'<button type="button" class="say" data-a="{key}-en">▶ English</button></div>')


def body():
    out = []
    add = out.append
    add('<h2>明天怎么复习（约 1 小时）</h2><div class="card"><ol>'
        '<li><b>第 1 遍（20 分钟）听懂：</b>点底部“中英连听”，一边听一边看第 2、3 部分。</li>'
        '<li><b>第 2 遍（20 分钟）记词：</b>听第 1 部分单词，再做第 7 部分听写。</li>'
        '<li><b>第 3 遍（20 分钟）考自己：</b>做第 5 部分选择题和第 8 部分简答题。错的回头再听。</li>'
        '</ol>考试当天早上：听一遍“英文连听”，再看第 6 部分易错点。</div>')

    add('<h2>1. 先认识 20 个关键词</h2><div class="grid">')
    for i, en, zh in WORDS:
        add(f'<div class="card word"><b lang="en">{esc(en)}</b><div>{esc(zh)}</div>{say(i)}</div>')
    add('</div>')

    add('<h2>2. 故事顺序：六步时间线</h2>')
    for n, (i, when, en, zh) in enumerate(TIMELINE, 1):
        add(f'<div class="card"><b>第 {n} 步 · {esc(when)}</b><div>{esc(zh)}</div><div class="en-box" lang="en">{esc(en)}</div>{say(i)}</div>')

    add('<div class="head"><h2>3. 十大考点</h2><button type="button" class="btn btn-outline" id="toggle-blur">遮住英文，自己说</button></div><div id="points">')
    for n, (i, title, zh, en, keys) in enumerate(POINTS, 1):
        add(f'<div class="card"><b>{n}. {esc(title)}</b><div>{esc(zh)}</div><div class="en-box" lang="en">{esc(en)}</div>'
            f'<div class="keys">必背词：<span lang="en">{esc(keys)}</span></div>{say(i)}</div>')
    add('</div>')

    add('<h2>4. 万能句型（考哪种题就套哪一个）</h2>')
    for i, title, how, shown, _spoken in FRAMES:
        add(f'<div class="card"><b>{esc(title)}</b><div>{esc(how)}</div><div class="en-box" lang="en">{esc(shown)}</div>{say(i)}</div>')

    add(f'<h2>5. 选择题小测（{len(QUIZ)} 题，点了马上知道对错）</h2><div class="score" id="score"></div><div id="quiz">')
    for n, (q, zh, _opts, _why) in enumerate(QUIZ, 1):
        add(f'<div class="card" data-q="{n - 1}"><b lang="en">{n}. {esc(q)}</b><div>{esc(zh)}</div>{say(f"m{n}")}<div class="opts"></div><div class="why"></div></div>')
    add('</div><button type="button" class="btn btn-outline" id="redo">重做一遍（选项会换顺序）</button>')

    add('<h2>6. 笔记里的易错点</h2>')
    for i, wrong, right, zh, _spoken in FIXES:
        add(f'<div class="card"><div class="bad">✗ {esc(wrong)}</div><div class="good" lang="en">✓ {esc(right)}</div><div>{esc(zh)}</div>{say(i)}</div>')

    add('<h2>7. 听写拼单词（点“听”，打出来，对了变绿）</h2><div class="card" id="spell">')
    words = {i: (en, zh) for i, en, zh in WORDS}
    rows = [(i, words[i][0], words[i][1].split('：')[0]) for i in SPELL] + SPELL_EXTRA
    for n, (i, en, zh) in enumerate(rows, 1):
        add(f'<div class="spell"><span class="nm">{n}. {esc(zh)}</span><button type="button" class="say" data-a="{i}-en">▶ 听</button>'
            f'<input data-ans="{esc(en.lower())}" autocomplete="off" autocorrect="off" autocapitalize="off" spellcheck="false" aria-label="第 {n} 个单词"><span class="mark"></span></div>')
    add('</div>')

    add('<h2>8. 简答题（先自己写，再看参考答案）</h2>')
    for n, (i, q, zh, ans, ans_zh, pts) in enumerate(PRACTICE, 1):
        lis = ''.join(f'<li>{esc(p)}</li>' for p in pts)
        add(f'<div class="card"><b lang="en">Q{n}. {esc(q)}</b><div>{esc(zh)}</div>{say(i + "q")}'
            f'<textarea id="{i}" placeholder="用英文写 2 到 3 句"></textarea>'
            f'<details><summary>看参考答案和得分点</summary><div class="en-box" lang="en">{esc(ans)}</div><div>{esc(ans_zh)}</div>'
            f'<div>对照得分点，看自己写到了几个：<ul>{lis}</ul></div>{say(i)}</details></div>')
    return '\n'.join(out)


PAGE = r'''<!DOCTYPE html>
<html lang="zh-Hans">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>法国大革命考前复习（中英有声版）</title>
<style>
:root { --bg-paper: #FAF8F5; --ink: #1f2328; --muted: #57606a; --accent: #0969da; --soft: #eef6ff; --border: #d0d7de; --ok: #1a7f37; --warn: #cf222e; }
* { box-sizing: border-box; }
body { margin: 0; padding: 20px 12px 180px; background: var(--bg-paper); color: var(--ink); font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", "PingFang SC", "Microsoft YaHei", sans-serif; line-height: 1.75; }
#progress-bar { position: fixed; top: 0; left: 0; height: 4px; width: 0; background: var(--accent); z-index: 999; }
.container { max-width: 720px; margin: 0 auto; }
.source-badge { display: inline-block; font-size: .82rem; color: var(--warn); background: #ffebe9; border: 1px solid #ff8182; border-radius: 999px; padding: 2px 10px; font-weight: 700; }
h1 { font-size: 1.5rem; margin: 10px 0 4px; }
h2 { font-size: 1.15rem; border-left: 4px solid var(--accent); padding-left: 10px; margin: 30px 0 10px; }
.head { display: flex; justify-content: space-between; align-items: end; flex-wrap: wrap; gap: 8px; }
.card { background: #fff; border: 1px solid var(--border); border-radius: 10px; padding: 12px 14px; margin: 10px 0; }
.grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(230px, 1fr)); gap: 8px; }
.grid .card { margin: 0; }
.word b { font-size: 1.2rem; }
.en-box { background: var(--soft); border: 1px solid #b6e3ff; border-radius: 6px; padding: 8px 12px; margin-top: 6px; font-family: Georgia, serif; font-size: 1.02rem; }
.blur-mode .en-box, .blur-mode .keys span { filter: blur(6px); cursor: pointer; user-select: none; }
.blur-mode .reveal { filter: none !important; }
.keys { font-size: .9rem; color: var(--muted); margin-top: 6px; }
.says { display: flex; gap: 6px; margin-top: 8px; flex-wrap: wrap; }
.say { border: 1px solid var(--accent); background: #fff; color: var(--accent); border-radius: 999px; padding: 5px 14px; font-size: .9rem; font-weight: 600; cursor: pointer; }
.say.on { background: var(--accent); color: #fff; }
.btn { border: 1px solid var(--accent); background: var(--accent); color: #fff; border-radius: 6px; padding: 7px 12px; font-weight: 700; cursor: pointer; font-size: .9rem; }
.btn-outline { background: #fff; color: var(--accent); }
.opts { display: grid; gap: 6px; margin-top: 8px; }
.opts button { text-align: left; border: 1px solid var(--border); background: #f6f8fa; color: var(--ink); border-radius: 6px; padding: 9px 12px; font-size: .97rem; cursor: pointer; }
.opts button.right { background: #dafbe1; border-color: var(--ok); }
.opts button.wrong { background: #ffebe9; border-color: var(--warn); }
.why { margin-top: 6px; }
.score { font-weight: 800; font-size: 1.05rem; }
.bad { color: var(--warn); } .good { color: var(--ok); font-weight: 700; }
.spell { display: flex; gap: 8px; align-items: center; flex-wrap: wrap; margin: 10px 0; }
.spell .nm { flex: 0 0 8em; }
.spell input { border: 1px solid var(--border); border-radius: 6px; padding: 7px 10px; font-size: 1rem; width: 160px; }
.spell input.ok { border-color: var(--ok); background: #dafbe1; }
.spell input.err { border-color: var(--warn); background: #ffebe9; }
textarea { width: 100%; min-height: 80px; margin: 8px 0; border: 1px solid var(--border); border-radius: 7px; padding: 8px 10px; font: inherit; }
summary { cursor: pointer; font-weight: 700; color: var(--accent); }
.epistemic-box { margin-top: 24px; padding: 12px 16px; border: 1px solid var(--border); border-radius: 8px; font-size: .88rem; color: var(--muted); }
#player { position: fixed; left: 0; right: 0; bottom: 0; background: #fff; border-top: 1px solid var(--border); padding: 7px 8px calc(7px + env(safe-area-inset-bottom)); z-index: 998; }
#player .row { max-width: 720px; margin: 0 auto; display: flex; gap: 6px; flex-wrap: wrap; justify-content: center; }
#player audio { width: 100%; height: 34px; }
#player button { padding: 5px 9px; font-size: .84rem; }
#player .rate.on { background: var(--accent); color: #fff; }
</style>
</head>
<body>
<div id="progress-bar"></div>
<main class="container">
<span class="source-badge">Social Studies 9 · 考前复习</span>
<h1>法国大革命 French Revolution</h1>
<p>每一块都有“▶ 中文”和“▶ English”。先听中文弄懂意思，再听英文记答案。考试要用英文写。</p>
__BODY__
<div class="epistemic-box">内容按课堂笔记和复习单整理。数字和说法如果和课本不一样，以课本和老师讲的为准。</div>
</main>
<div id="player"><div class="row">
<audio id="au" controls preload="none"></audio>
<button type="button" class="btn" data-all="all-zh-en">▶ 中英连听</button>
<button type="button" class="btn" data-all="all-en">▶ 英文连听</button>
<button type="button" class="btn" data-all="all-words">▶ 单词连听</button>
<button type="button" class="btn btn-outline rate" data-rate="1">1×</button>
<button type="button" class="btn btn-outline rate" data-rate="1.2">1.2×</button>
<button type="button" class="btn btn-outline rate" data-rate="1.5">1.5×</button>
</div></div>
<script>
(() => {
  const QUIZ = __QUIZ__;
  const $$ = s => [...document.querySelectorAll(s)];
  const store = { get(k) { try { return localStorage.getItem(k); } catch (e) { return null; } }, set(k, v) { try { localStorage.setItem(k, v); } catch (e) {} } };
  const au = document.getElementById("au");
  let rate = Number(store.get("cwcl_fr_rate")) || 1, current = null;
  const setRate = r => {
    rate = r; au.defaultPlaybackRate = r; au.playbackRate = r;
    $$(".rate").forEach(b => b.classList.toggle("on", Number(b.dataset.rate) === r));
    store.set("cwcl_fr_rate", String(r));
  };
  const mark = b => { if (current) current.classList.remove("on"); current = b; if (b) b.classList.add("on"); };
  const play = (name, btn) => {
    if (current === btn && !au.paused) { au.pause(); mark(null); return; }
    au.src = "audio/fr/" + name + ".mp3?v=__VER__"; setRate(rate); mark(btn); au.play().catch(() => mark(null));
  };
  $$(".say").forEach(b => b.addEventListener("click", () => play(b.dataset.a, b)));
  $$("[data-all]").forEach(b => b.addEventListener("click", () => play(b.dataset.all, b)));
  $$(".rate").forEach(b => b.addEventListener("click", () => setRate(Number(b.dataset.rate))));
  au.addEventListener("ended", () => mark(null));
  au.addEventListener("play", () => { au.playbackRate = rate; });
  setRate(rate);

  const points = document.getElementById("points"), tb = document.getElementById("toggle-blur");
  tb.addEventListener("click", () => {
    const on = points.classList.toggle("blur-mode");
    tb.textContent = on ? "显示英文" : "遮住英文，自己说";
    $$("#points .reveal").forEach(x => x.classList.remove("reveal"));
  });
  $$("#points .en-box, #points .keys span").forEach(x => x.addEventListener("click", () => x.classList.toggle("reveal")));

  let right = 0, done = 0;
  const score = document.getElementById("score");
  const show = () => { score.textContent = "答对 " + right + " / " + QUIZ.length + (done === QUIZ.length ? "（做完了）" : ""); };
  const shuffle = a => { for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const deal = () => {
    right = 0; done = 0; show();
    $$("#quiz .card").forEach(card => {
      const q = QUIZ[Number(card.dataset.q)], opts = card.querySelector(".opts"), why = card.querySelector(".why");
      let answered = false;
      opts.textContent = ""; why.textContent = "";
      shuffle(q.o.slice()).forEach(text => {
        const b = document.createElement("button");
        b.type = "button"; b.lang = "en"; b.textContent = text;
        b.addEventListener("click", () => {
          if (answered) return;
          answered = true; done++;
          const ok = text === q.o[0];
          if (ok) right++; else b.classList.add("wrong");
          [...opts.children].find(x => x.textContent === q.o[0]).classList.add("right");
          why.textContent = (ok ? "✓ 答对了。" : "✗ 再记一下。") + q.w;
          show();
        });
        opts.appendChild(b);
      });
    });
  };
  document.getElementById("redo").addEventListener("click", deal);
  deal();

  $$("#spell input").forEach(inp => inp.addEventListener("input", () => {
    const v = inp.value.trim().toLowerCase(), a = inp.dataset.ans, mk = inp.nextElementSibling;
    inp.classList.remove("ok", "err"); mk.textContent = "";
    if (v === a) { inp.classList.add("ok"); mk.textContent = "✓ 对了"; }
    else if (v.length >= a.length) { inp.classList.add("err"); mk.textContent = "✗ 再听一遍"; }
  }));
  $$("textarea").forEach(t => {
    t.value = store.get("cwcl_fr_" + t.id) || "";
    t.addEventListener("input", () => store.set("cwcl_fr_" + t.id, t.value));
  });
  addEventListener("scroll", () => {
    const h = document.documentElement.scrollHeight - innerHeight;
    document.getElementById("progress-bar").style.width = (h > 0 ? scrollY / h * 100 : 0) + "%";
  });
})();
</script>
</body>
</html>
'''


def build_page():
    quiz = json.dumps([{'o': o, 'w': w} for _q, _z, o, w in QUIZ], ensure_ascii=False)
    page = PAGE.replace('__BODY__', body()).replace('__QUIZ__', quiz).replace('__VER__', VERSION)
    with open('fr.html', 'w', encoding='utf-8', newline='\n') as f:
        f.write(page)


if __name__ == '__main__':
    asyncio.run(build_audio())
    build_page()
