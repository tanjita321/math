# 產生一上題庫 data/g1a.js（固定亂數種子，題號不會變）
# 題目裡的「〈主角〉」在網頁載入時換成 js/site.js 設定的名字（家用版可在 js/site-local.js 改成自己孩子的名字）
# 用法：python3 tools/make_g1a.py
import json, random, os
random.seed(20261201)

FRUITS = ['🍎', '🍊', '🍓', '🍌', '🍇', '🍒', '🥕', '🍪', '🎈', '⭐', '🐟', '🌷']
ANIMALS = ['🐶', '🐱', '🐰', '🐻', '🐼', '🐸', '🐷', '🐥', '🐵', '🦁']
NAMES = ['〈主角〉', '小明', '妹妹', '哥哥', '小美', '阿嬤', '爸爸', '媽媽']

units = []
def unit(uid, title, desc):
    u = {'id': uid, 'title': title, 'desc': desc, 'questions': []}
    units.append(u)
    return u
def add(u, **q):
    q['id'] = f"1a-{u['id']}-{len(u['questions'])+1:02d}"
    u['questions'].append(q)
def shuffled(xs):
    xs = list(xs); random.shuffle(xs); return xs
def choice_q(u, q, correct, wrongs, **kw):
    opts = shuffled([correct] + list(wrongs))
    add(u, type='choice', q=q, opts=[str(o) for o in opts], a=opts.index(correct), **kw)

# ---------- 1 數到10 ----------
u = unit('u1', '數到10', '數一數、認識0到10、比多少')
for n in [3, 7, 5, 9, 10, 6]:
    e = random.choice(FRUITS)
    add(u, type='fill', q=f'數一數，有幾個？{{{{pics:{e}:{n}}}}}一共有 {{}} 個', a=[n])
add(u, type='fill', q='盤子裡沒有東西，是 {} 個。{{pics:🍽️:1}}', a=[0])
for start in [2, 5, 6]:
    seq = list(range(start, start + 4))
    k = random.randrange(1, 4)
    txt = '，'.join('{}' if i == k else str(x) for i, x in enumerate(seq))
    add(u, type='fill', q=f'接著數數看：{txt}', a=[seq[k]])
add(u, type='fill', q='倒著數：10，9，8，{}，6', a=[7])
for n in [4, 8]:
    e = random.choice(FRUITS)
    wrongs = [n - 1, n + 1]
    opts = shuffled([n] + wrongs)
    add(u, type='choice', q=f'哪一組有 {n} 個？', opts=[f'{{{{pics:{e}:{k}}}}}' for k in opts], a=opts.index(n))
add(u, type='choice', q='哪一盤比較多？', opts=['{{pics:🍓:6}}', '{{pics:🍓:4}}'], a=0)
add(u, type='choice', q='哪一盤比較少？', opts=['{{pics:🍪:8}}', '{{pics:🍪:5}}'], a=1)
add(u, type='tf', q='{{pics:🍎:5}}比{{pics:🍎:3}}多。', a=True)
add(u, type='tf', q='0 比 1 大。', a=False)
add(u, type='tf', q='9 的下一個數是 10。', a=True)
add(u, type='match', q='連連看：數字和數量配一配', left=['3', '6', '8', '10'],
    right=['{{pics:●:3}}', '{{pics:●:6}}', '{{pics:●:8}}', '{{pics:●:10}}'], a=[0, 1, 2, 3])
add(u, type='order', q='從小排到大，依序點一點', items=['7', '2', '9', '4', '0'], a=[4, 1, 3, 0, 2])

# ---------- 2 比長短 ----------
u = unit('u2', '比長短', '直接比較、用迴紋針量長度')
pairs = [(7, 4), (5, 9), (6, 3)]
for a_, b_ in pairs:
    longer = 0 if a_ > b_ else 1
    add(u, type='choice', q='哪一條比較長？', opts=[f'{{{{bar:{a_}:#f28b82}}}}', f'{{{{bar:{b_}:#8ab4f8}}}}'], a=longer, col=True)
for lens in [(6, 3, 8), (5, 9, 2)]:
    shortest = lens.index(min(lens))
    colors = ['#f28b82', '#81c995', '#fdd663']
    add(u, type='choice', q='哪一條最短？', opts=[f'{{{{bar:{l}:{c}}}}}' for l, c in zip(lens, colors)], a=shortest, col=True)
for n in [4, 6, 3, 7]:
    add(u, type='fill', q=f'鉛筆有幾個迴紋針長？{{{{measure:{n}}}}}大約 {{}} 個迴紋針長', a=[n])
add(u, type='tf', q='比長短的時候，兩樣東西的一端要對齊。', a=True)
add(u, type='tf', q='{{bar:8:#f28b82}}{{bar:5:#8ab4f8}}紅色的比藍色的短。', a=False)
add(u, type='choice', q='紅色有 5 個迴紋針長，藍色有 7 個迴紋針長，哪一條比較長？', opts=['紅色', '藍色', '一樣長'], a=1)
add(u, type='choice', q='用一樣的迴紋針量，鉛筆 6 個長，橡皮擦 2 個長，誰比較短？', opts=['鉛筆', '橡皮擦'], a=1)
add(u, type='fill', q='黃色有 8 個迴紋針長，綠色有 5 個迴紋針長，黃色比綠色長 {} 個迴紋針。', a=[3])

# ---------- 3 順序與位置 ----------
u = unit('u3', '順序與位置', '第幾個、前後左右')
for i in range(4):
    row = random.sample(ANIMALS, 6)
    k = random.randrange(1, 6)
    others = random.sample([x for j, x in enumerate(row) if j != k], 2)
    opts = shuffled([row[k]] + others)
    add(u, type='choice', q=f'從左邊數來第 {k+1} 個是誰？{{{{row:{",".join(row)}}}}}', opts=opts, a=opts.index(row[k]))
for i in range(3):
    row = random.sample(ANIMALS, 6)
    k = random.randrange(0, 6)
    add(u, type='fill', q=f'{row[k]} 從左邊數來排第幾個？{{{{row:{",".join(row)}}}}}第 {{}} 個', a=[k + 1])
for i in range(2):
    row = random.sample(ANIMALS, 6)
    k = random.randrange(0, 6)
    add(u, type='fill', q=f'{row[k]} 從右邊數來排第幾個？{{{{row:{",".join(row)}}}}}第 {{}} 個', a=[6 - k])
add(u, type='fill', q='小朋友排隊，〈主角〉前面有 3 個人，〈主角〉排第 {} 個。', a=[4])
add(u, type='fill', q='排隊的小朋友，從前面數來第 5 個是小明，小明前面有 {} 個人。', a=[4])
add(u, type='choice', q='「3個」和「第3個」一樣嗎？', opts=['一樣', '不一樣'], a=1)
add(u, type='tf', q='{{row:🐶,🐱,🐰}}🐱 的左邊是 🐶。', a=True)
add(u, type='tf', q='{{row:🍎,🍌,🍇,🍓}}🍇 在 🍌 的左邊。', a=False)
add(u, type='choice', q='哪一個在最右邊？{{row:🚗,🚌,🚲,🚀}}', opts=['🚗', '🚲', '🚀'], a=2)

# ---------- 4 分與合 ----------
u = unit('u4', '分與合', '10以內的分解與合成')
seen = set()
while len([q for q in u['questions'] if q['type'] == 'fill']) < 8:
    t = random.randint(4, 10); p = random.randint(1, t - 1)
    if (t, p) in seen: continue
    seen.add((t, p))
    if len(seen) % 2:
        add(u, type='fill', q=f'{t} 可以分成 {p} 和 {{}}', a=[t - p])
    else:
        add(u, type='fill', q=f'{p} 和 {{}} 合起來是 {t}', a=[t - p])
add(u, type='fill', q='{{pics:🍬:7}}7 顆糖分給兩個人，哥哥拿 4 顆，弟弟拿 {} 顆。', a=[3])
add(u, type='fill', q='5 可以分成 1 和 {}，也可以分成 2 和 {}', a=[4, 3])
add(u, type='match', q='連連看：合起來是 10 的配一對', left=['1', '3', '6', '8'], right=['9', '7', '4', '2'], a=[0, 1, 2, 3])
add(u, type='match', q='連連看：合起來是 7 的配一對', left=['2', '5', '4', '0'], right=['5', '2', '3', '7'], a=[0, 1, 2, 3])
add(u, type='choice', q='8 可以分成哪兩個數？', opts=['3 和 5', '4 和 3', '6 和 1'], a=0)
add(u, type='tf', q='9 可以分成 4 和 5。', a=True)
add(u, type='tf', q='6 可以分成 2 和 3。', a=False)

# ---------- 5 認識形狀 ----------
u = unit('u5', '認識形狀', '平面圖形與立體形狀')
shapes = [('triangle', '三角形'), ('circle', '圓形'), ('square', '正方形'), ('rect', '長方形')]
for key, name in shapes:
    others = [k for k, _ in shapes if k != key]
    opts = shuffled([key] + random.sample(others, 2))
    add(u, type='choice', q=f'哪一個是{name}？', opts=[f'{{{{shape:{k}}}}}' for k in opts], a=opts.index(key))
add(u, type='match', q='連連看：圖形和名稱', left=['{{shape:triangle}}', '{{shape:circle}}', '{{shape:square}}', '{{shape:rect}}'],
    right=['三角形', '圓形', '正方形', '長方形'], a=[0, 1, 2, 3])
add(u, type='fill', q='有幾個三角形？{{shapes:triangle,circle,triangle,square,triangle,circle}}有 {} 個', a=[3])
add(u, type='fill', q='有幾個圓形？{{shapes:circle,rect,circle,circle,triangle,circle,square}}有 {} 個', a=[4])
add(u, type='fill', q='三角形有 {} 個角。{{shape:triangle}}', a=[3])
add(u, type='fill', q='正方形有 {} 條邊。{{shape:square}}', a=[4])
add(u, type='choice', q='哪一個最容易滾動？', opts=['⚽ 球', '📦 箱子', '🧊 方塊'], a=0)
add(u, type='choice', q='哪一個的形狀像箱子（長方體）？', opts=['🥫 罐頭', '📦 紙箱', '🏀 籃球'], a=1)
add(u, type='choice', q='罐頭 🥫 的形狀像哪一個？', opts=['球', '圓柱', '箱子'], a=1)
add(u, type='tf', q='圓形沒有角。', a=True)
add(u, type='tf', q='三角形有 4 條邊。', a=False)
add(u, type='tf', q='球可以疊得很高很穩。', a=False)

# ---------- 6 加法 ----------
u = unit('u6', '10以內的加法', '加法算式與應用題')
used = set()
while len(used) < 8:
    a_, b_ = random.randint(1, 8), random.randint(1, 8)
    if a_ + b_ > 10 or (a_, b_) in used: continue
    used.add((a_, b_))
    add(u, type='fill', q=f'{a_} + {b_} = {{}}', a=[a_ + b_], big=True)
add(u, type='fill', q='0 + 6 = {}', a=[6], big=True)
add(u, type='fill', q='3 + {} = 8', a=[5], big=True)
add(u, type='fill', q='{} + 4 = 9', a=[5], big=True)
add(u, type='fill', q='{{pics:🍎:4}} 和 {{pics:🍎:3}} 合起來，4 + 3 = {}', a=[7])
stories = [
    ('{n}有 {a} 顆蘋果，媽媽又給{n} {b} 顆，{n}一共有幾顆？', '顆'),
    ('樹上有 {a} 隻小鳥，又飛來 {b} 隻，現在有幾隻？', '隻'),
    ('{n}看了 {a} 本書，又看了 {b} 本，一共看了幾本？', '本'),
    ('盒子裡有 {a} 枝紅筆和 {b} 枝藍筆，一共有幾枝筆？', '枝'),
]
for tpl, unit_ in stories:
    a_, b_ = random.randint(2, 6), random.randint(1, 4)
    add(u, type='write', q=tpl.format(n=random.choice(NAMES), a=a_, b=b_) + '\n請寫算式和答案。', a=a_ + b_, op='+', unit=unit_)
add(u, type='tf', q='5 + 3 = 3 + 5', a=True)
add(u, type='tf', q='4 + 4 = 9', a=False)
add(u, type='choice', q='哪一題的答案是 7？', opts=['3 + 4', '2 + 4', '5 + 3'], a=0)
add(u, type='match', q='連連看：算式和答案', left=['2 + 3', '6 + 2', '1 + 8', '4 + 6'], right=['5', '8', '9', '10'], a=[0, 1, 2, 3])

# ---------- 7 減法 ----------
u = unit('u7', '10以內的減法', '減法算式與應用題')
used = set()
while len(used) < 8:
    a_ = random.randint(3, 10); b_ = random.randint(1, a_)
    if (a_, b_) in used: continue
    used.add((a_, b_))
    add(u, type='fill', q=f'{a_} - {b_} = {{}}', a=[a_ - b_], big=True)
add(u, type='fill', q='6 - 0 = {}', a=[6], big=True)
add(u, type='fill', q='9 - {} = 4', a=[5], big=True)
add(u, type='fill', q='{} - 3 = 5', a=[8], big=True)
add(u, type='fill', q='{{pics:🎈:8}}8 個氣球飛走了 3 個，還剩 {} 個。', a=[5])
stories = [
    ('{n}有 {a} 顆糖，吃掉 {b} 顆，還剩幾顆？', '顆'),
    ('池塘裡有 {a} 隻青蛙，跳走了 {b} 隻，還剩幾隻？', '隻'),
    ('{n}有 {a} 元，買文具花了 {b} 元，還剩幾元？', '元'),
    ('紅色花有 {a} 朵，黃色花有 {b} 朵，紅色花比黃色花多幾朵？', '朵'),
]
for tpl, unit_ in stories:
    a_ = random.randint(6, 10); b_ = random.randint(1, a_ - 2)
    add(u, type='write', q=tpl.format(n=random.choice(NAMES), a=a_, b=b_) + '\n請寫算式和答案。', a=a_ - b_, op='-', unit=unit_)
add(u, type='tf', q='7 - 7 = 0', a=True)
add(u, type='tf', q='10 - 4 = 5', a=False)
add(u, type='choice', q='哪一題的答案是 3？', opts=['9 - 6', '8 - 4', '7 - 2'], a=0)
add(u, type='match', q='連連看：算式和答案', left=['5 - 1', '9 - 3', '10 - 8', '7 - 0'], right=['4', '6', '2', '7'], a=[0, 1, 2, 3])

# ---------- 8 數到30 ----------
u = unit('u8', '數到30', '十和一、30以內數的順序與大小')
for t, o in [(1, 4), (2, 3), (1, 0), (2, 7)]:
    add(u, type='fill', q=f'{{{{tens:{t}:{o}}}}}{t} 個十和 {o} 個一是 {{}}', a=[t * 10 + o])
for n in [16, 25, 30]:
    add(u, type='fill', q=f'{n} 是 {{}} 個十和 {{}} 個一', a=[n // 10, n % 10])
for start in [11, 18, 24]:
    seq = list(range(start, start + 5))
    k = random.randrange(1, 5)
    txt = '，'.join('{}' if i == k else str(x) for i, x in enumerate(seq))
    add(u, type='fill', q=f'接著數：{txt}', a=[seq[k]])
add(u, type='fill', q='2，4，6，8，{}，12（2 個 2 個數）', a=[10])
add(u, type='fill', q='5，10，15，{}，25（5 個 5 個數）', a=[20])
for a_, b_ in [(17, 21), (29, 19), (14, 14), (23, 26)]:
    sym = '>' if a_ > b_ else '<' if a_ < b_ else '='
    add(u, type='choice', q=f'比大小：{a_} ○ {b_}，○ 裡要填什麼？', opts=['>', '<', '='], a=['>', '<', '='].index(sym), big=True)
add(u, type='choice', q='哪一個數最大？', opts=['19', '28', '22'], a=1)
add(u, type='order', q='從小排到大，依序點一點', items=['21', '12', '30', '18'], a=[1, 3, 0, 2])
add(u, type='tf', q='20 的前一個數是 21。', a=False)
add(u, type='tf', q='13 比 31 小。', a=True)

# ---------- 9 認識時鐘 ----------
u = unit('u9', '認識時鐘', '整點和半點')
times = [(3, 0), (8, 0), (11, 0), (6, 30), (2, 30), (9, 30)]
for h, m in times:
    def lab(h, m): return f'{h} 點' if m == 0 else f'{h} 點半'
    wrongs = {lab(h % 12 + 1, m), lab(h, 30 - m) if True else None, lab((h + 5) % 12 + 1, m)}
    wrongs.discard(lab(h, m))
    choice_q(u, f'現在是幾點？{{{{clock:{h}:{m}}}}}', lab(h, m), sorted(wrongs)[:2])
add(u, type='choice', q='哪一個時鐘是 4 點？', opts=['{{clock:4:0}}', '{{clock:12:20}}', '{{clock:5:0}}'], a=0)
add(u, type='choice', q='哪一個時鐘是 7 點半？', opts=['{{clock:6:30}}', '{{clock:7:30}}', '{{clock:7:0}}'], a=1)
add(u, type='fill', q='短針指著 5，長針指著 12，是 {} 點。', a=[5])
add(u, type='fill', q='{{clock:10:0}}現在是 {} 點。', a=[10])
add(u, type='fill', q='{{clock:1:30}}現在是 {} 點半。', a=[1])
add(u, type='tf', q='整點的時候，長針指著 12。', a=True)
add(u, type='tf', q='半點的時候，長針指著 3。', a=False)
add(u, type='match', q='連連看：時鐘和時間', left=['{{clock:12:0}}', '{{clock:3:30}}', '{{clock:9:0}}'], right=['12 點', '3 點半', '9 點'], a=[0, 1, 2])

# ---------- 10 總複習 ----------
u = unit('u10', '加減總複習', '加減混合與應用')
for a_, b_, op in [(4, 5, '+'), (10, 6, '-'), (3, 7, '+'), (8, 8, '-'), (2, 6, '+'), (9, 2, '-')]:
    add(u, type='fill', q=f'{a_} {op} {b_} = {{}}', a=[a_ + b_ if op == '+' else a_ - b_], big=True)
add(u, type='fill', q='3 + 2 + 4 = {}', a=[9], big=True)
add(u, type='fill', q='10 - 3 - 2 = {}', a=[5], big=True)
add(u, type='write', q='公車上有 6 個人，到站後下車 2 個人，車上還有幾個人？\n請寫算式和答案。', a=4, op='-', unit='人')
add(u, type='write', q='〈主角〉有 5 張貼紙，姊姊又送她 5 張，〈主角〉現在有幾張貼紙？\n請寫算式和答案。', a=10, op='+', unit='張')
add(u, type='write', q='籃子裡有 9 顆橘子，拿走 4 顆，還剩幾顆？\n請寫算式和答案。', a=5, op='-', unit='顆')
for l, r in [((3, '+', 4), 8), ((9, '-', 2), 7), ((5, '+', 5), 9)]:
    v = l[0] + l[2] if l[1] == '+' else l[0] - l[2]
    sym = '>' if v > r else '<' if v < r else '='
    add(u, type='choice', q=f'比大小：{l[0]} {l[1]} {l[2]} ○ {r}', opts=['>', '<', '='], a=['>', '<', '='].index(sym), big=True)
add(u, type='tf', q='6 + 3 和 10 - 1 的答案一樣。', a=True)
add(u, type='tf', q='8 - 5 比 2 + 2 大。', a=False)
add(u, type='choice', q='哥哥有 7 顆球，弟弟有 3 顆球，哥哥比弟弟多幾顆？', opts=['3 顆', '4 顆', '10 顆'], a=1)

# ---------- 加減應用題加強（2026-12-02 新增；用獨立亂數，舊題目與題號不變）----------
rng = random.Random(20261202)
PEOPLE = ['〈主角〉', '小明', '小美', '妹妹', '哥哥', '姊姊', '弟弟', '阿明', '小華', '安安']
def two():
    return rng.sample(PEOPLE, 2)

# 每個情境：(題目樣板, 單位, 運算, 情境名稱)；運算 '+' 答案 a+b，'-' 答案 a-b
ADD_T = [
    ('{n}有 {a} 個橡皮擦，{m}有 {b} 個橡皮擦，兩個人合起來有幾個？', '個', '合起來'),
    ('籃子裡有 {a} 顆橘子，{n}又放進去 {b} 顆，現在籃子裡有幾顆？', '顆', '又放進去'),
    ('公園裡有 {a} 隻小狗在玩，又跑來 {b} 隻，現在有幾隻小狗？', '隻', '又來了'),
    ('{n}有 {a} 張貼紙，{m}比{n}多 {b} 張，{m}有幾張貼紙？', '張', '比多'),
    ('花瓶裡有 {a} 朵紅花和 {b} 朵黃花，一共有幾朵花？', '朵', '兩種合起來'),
    ('{n}早上吃了 {a} 顆葡萄，下午又吃了 {b} 顆，一共吃了幾顆？', '顆', '先後合起來'),
    ('停車場有 {a} 輛車，又開進來 {b} 輛，現在有幾輛車？', '輛', '又來了'),
    ('書架上層有 {a} 本書，下層有 {b} 本書，書架上一共有幾本書？', '本', '兩種合起來'),
    ('{n}吃掉 {b} 塊餅乾以後，還剩下 {a} 塊，{n}原來有幾塊餅乾？', '塊', '原來有幾個'),
    ('魚缸裡有 {a} 條金魚，{n}又買了 {b} 條放進去，現在魚缸裡有幾條金魚？', '條', '又放進去'),
    ('{n}拍了 {a} 下球，{m}比{n}多拍 {b} 下，{m}拍了幾下？', '下', '比多'),
    ('教室裡有 {a} 個男生和 {b} 個女生，一共有幾個小朋友？', '個', '兩種合起來'),
    ('{n}有 {a} 元，媽媽又給{n} {b} 元，{n}現在有幾元？', '元', '又給'),
    ('樹上有 {a} 顆蘋果，地上有 {b} 顆蘋果，一共有幾顆蘋果？', '顆', '兩種合起來'),
]
SUB_T = [
    ('盤子裡有 {a} 塊餅乾，{n}吃掉 {b} 塊，盤子裡還剩幾塊？', '塊', '拿走'),
    ('電線上有 {a} 隻小鳥，飛走了 {b} 隻，還剩幾隻？', '隻', '離開'),
    ('{n}有 {a} 枝鉛筆，送給{m} {b} 枝，{n}還剩幾枝？', '枝', '送走'),
    ('{n}有 {a} 顆彈珠，{m}有 {b} 顆彈珠，{n}比{m}多幾顆？', '顆', '比多少'),
    ('紅色氣球有 {a} 個，藍色氣球有 {b} 個，藍色氣球比紅色氣球少幾個？', '個', '比少'),
    ('教室裡有 {a} 個小朋友，其中 {b} 個是男生，女生有幾個？', '個', '其中一部分'),
    ('{n}想收集 {a} 張卡片，現在已經有 {b} 張，還差幾張？', '張', '還差幾個'),
    ('{n}有 {a} 元，{m}比{n}少 {b} 元，{m}有幾元？', '元', '比少'),
    ('公車上有 {a} 個人，到站後下車 {b} 個人，車上還有幾個人？', '人', '離開'),
    ('一盒雞蛋有 {a} 顆，不小心打破了 {b} 顆，沒有破的有幾顆？', '顆', '其中一部分'),
    ('{n}有 {a} 張色紙，做勞作用掉 {b} 張，還剩幾張？', '張', '用掉'),
    ('池塘裡有 {a} 隻鴨子，其中 {b} 隻在岸上，在水裡的有幾隻？', '隻', '其中一部分'),
    ('{n}跳繩跳了 {a} 下，{m}跳了 {b} 下，{m}比{n}少跳幾下？', '下', '比少'),
    ('冰箱裡有 {a} 瓶牛奶，喝掉了 {b} 瓶，還剩幾瓶？', '瓶', '拿走'),
]

NV = 6  # 每題準備幾組不同的數字，練習時隨機挑一組

def make_story(tpl, op):
    text, unit_, kind = tpl
    if op == '+':
        a = rng.randint(1, 7); b = rng.randint(1, 10 - a)
        ans = a + b
    else:
        a = rng.randint(4, 10); b = rng.randint(1, a - 1)
        ans = a - b
    n, m = two()
    return text.format(n=n, m=m, a=a, b=b), unit_, a, b, ans, kind

def with_variants(u, build, **fixed):
    vs = []
    seen = set()
    while len(vs) < NV:
        v = build()
        if v['q'] in seen: continue
        seen.add(v['q']); vs.append(v)
    add(u, **fixed, **vs[0], variants=vs)

def add_write(u, tpl, op):
    def build():
        q, unit_, a, b, ans, kind = make_story(tpl, op)
        return {'q': q + '\n請寫算式和答案。', 'a': ans}
    with_variants(u, build, type='write', op=op, unit=tpl[1], tag=tpl[2])

def add_judge(u, tpl, op):
    def build():
        q, *_ = make_story(tpl, op)
        return {'q': q + '\n這一題要用什麼方法算？'}
    with_variants(u, build, type='choice', opts=['加法 ＋', '減法 －'], a=0 if op == '+' else 1, tag=tpl[2])

def add_pick(u, tpl, op):
    def build():
        q, unit_, a, b, ans, kind = make_story(tpl, op)
        if op == '+':
            right = f'{a} + {b} = {a + b}'
            wrong = f'{max(a, b)} - {min(a, b)} = {max(a, b) - min(a, b)}'
        else:
            right = f'{a} - {b} = {a - b}'
            wrong = f'{a} + {b} = {a + b}'
        opts = [right, wrong]
        rng.shuffle(opts)
        return {'q': q + '\n哪一個算式是對的？', 'opts': opts, 'a': opts.index(right)}
    with_variants(u, build, type='choice', big=True, tag=tpl[2])

# 連續情境：後一問接著前一問的結果
CHAIN_T = {
    '++': [
        ('停車場有 {a} 輛車。\n開進來 {b} 輛，現在有 {} 輛。\n又開進來 {c} 輛，現在有 {} 輛。'),
        ('書架上有 {a} 本書。\n爸爸放上去 {b} 本，現在有 {} 本。\n媽媽又放上去 {c} 本，現在有 {} 本。'),
        ('{n}有 {a} 顆彈珠。\n{m}送給{n} {b} 顆，現在有 {} 顆。\n阿嬤又送給{n} {c} 顆，現在有 {} 顆。'),
    ],
    '--': [
        ('盤子裡本來有 {a} 顆糖果。\n{n}吃掉 {b} 顆，剩下 {} 顆。\n又吃掉 {c} 顆，剩下 {} 顆。'),
        ('籃子裡有 {a} 顆蘋果。\n{n}拿走 {b} 顆，剩下 {} 顆。\n{m}又拿走 {c} 顆，剩下 {} 顆。'),
        ('{n}有 {a} 張色紙。\n做花用掉 {b} 張，剩下 {} 張。\n做星星又用掉 {c} 張，剩下 {} 張。'),
    ],
    '+-': [
        ('公車上有 {a} 個人。\n到站後上車 {b} 個人，車上有 {} 個人。\n下一站下車 {c} 個人，車上還有 {} 個人。'),
        ('{n}有 {a} 元。\n媽媽給{n} {b} 元，現在有 {} 元。\n買鉛筆花了 {c} 元，剩下 {} 元。'),
    ],
    '-+': [
        ('樹上有 {a} 隻小鳥。\n飛走了 {b} 隻，剩下 {} 隻。\n又飛來 {c} 隻，現在有 {} 隻。'),
        ('冰箱裡有 {a} 瓶牛奶。\n喝掉了 {b} 瓶，剩下 {} 瓶。\n媽媽又買了 {c} 瓶放進去，現在有 {} 瓶。'),
    ],
}

def chain_nums(ops):
    while True:
        a = rng.randint(1, 10); b = rng.randint(1, 6); c = rng.randint(1, 6)
        x = a + b if ops[0] == '+' else a - b
        y = x + c if ops[1] == '+' else x - c
        if 0 < x <= 10 and 0 <= y <= 10 and (ops[0] == '+' or a >= 4):
            return a, b, c, x, y

def add_chain(u, tpl, ops):
    def build():
        a, b, c, x, y = chain_nums(ops)
        n, m = two()
        q = tpl.replace('{a}', str(a)).replace('{b}', str(b)).replace('{c}', str(c)).replace('{n}', n).replace('{m}', m)
        return {'q': q, 'a': [x, y]}
    with_variants(u, build, type='fill', tag='連續情境')

u6, u7, u10 = units[5], units[6], units[9]
u6['desc'] = '加法算式、看題目列算式'
u7['desc'] = '減法算式、看題目列算式'
u10['desc'] = '判斷用加法還是減法、列算式'

for t in ADD_T: add_write(u6, t, '+')
for t in rng.sample(ADD_T, 3): add_pick(u6, t, '+')
for t in CHAIN_T['++']: add_chain(u6, t, '++')
for t in SUB_T: add_write(u7, t, '-')
for t in rng.sample(SUB_T, 3): add_pick(u7, t, '-')
for t in CHAIN_T['--']: add_chain(u7, t, '--')

# 總複習：加減混在一起，要自己判斷
mixed = [(t, '+') for t in ADD_T] + [(t, '-') for t in SUB_T]
rng.shuffle(mixed)
for t, op in mixed[:8]: add_judge(u10, t, op)
for t, op in mixed[8:22]: add_write(u10, t, op)
for t, op in mixed[22:26]: add_pick(u10, t, op)
for ops in ['+-', '-+']:
    for t in CHAIN_T[ops]: add_chain(u10, t, ops)
add_chain(u10, CHAIN_T['--'][0], '--')
add_chain(u10, CHAIN_T['++'][0], '++')

# ---------- 一上補充題型（2026-12-02 第二次新增；獨立亂數，舊題目與題號不變）----------
r3 = random.Random(20261204)
def sh3(xs):
    xs = list(xs); r3.shuffle(xs); return xs
def ch3(u, q, correct, wrongs, **kw):
    opts = sh3([correct] + list(wrongs))
    add(u, type='choice', q=q, opts=[str(o) for o in opts], a=opts.index(correct), **kw)
U = {x['id']: x for x in units}

# 數到10：多1少1、一對一比多少、介於兩數中間
u = U['u1']
add(u, type='fill', q='比 5 多 1 的數是 {}，比 5 少 1 的數是 {}', a=[6, 4])
add(u, type='fill', q='比 3 多 2 的數是 {}', a=[5])
add(u, type='fill', q='比 9 少 2 的數是 {}', a=[7])
add(u, type='fill', q='7 和 9 中間的數是 {}', a=[8])
add(u, type='fill', q='{{pics:🐰:6}}\n{{pics:🥕:4}}\n一隻兔子配一根紅蘿蔔，兔子比紅蘿蔔多 {} 隻', a=[2])
add(u, type='fill', q='{{pics:🐶:3}}\n{{pics:🦴:7}}\n一隻小狗配一根骨頭，骨頭比小狗多 {} 根', a=[4])
add(u, type='fill', q='數一數：{{items:🐶,🐱,🐶,🐱,🐱,🐶,🐱}}🐱 有 {} 隻，🐶 有 {} 隻', a=[4, 3])
ch3(u, '哪一個數比 6 大，又比 8 小？', '7', ['5', '9'])
add(u, type='tf', q='0 表示一個都沒有。', a=True)
add(u, type='order', q='從大排到小，依序點一點', items=['3', '10', '6', '8', '1'], a=[1, 3, 2, 0, 4])

# 比長短：高矮、遞移比較、用方格量
u = U['u2']
ch3(u, '〈主角〉比小美高，小美比小明高，誰最矮？', '小明', ['〈主角〉', '小美'])
ch3(u, '哥哥比〈主角〉高，〈主角〉比妹妹高，誰最高？', '哥哥', ['〈主角〉', '妹妹'])
add(u, type='fill', q='紙條有幾格長？{{gridbar:6:#81c995:9}}有 {} 格長', a=[6])
add(u, type='fill', q='紅色{{gridbar:7:#f28b82:9}}藍色{{gridbar:4:#8ab4f8:9}}紅色比藍色長 {} 格', a=[3])
add(u, type='tf', q='彎彎的繩子要拉直，才能比長短。', a=True)
ch3(u, '比長短的時候，哪一種方法是對的？', '一端對齊，再看另一端', ['隨便放著看', '只看哪一條比較粗'])
add(u, type='order', q='從長排到短，依序點一點', items=['{{bar:4:#f28b82}}', '{{bar:7:#81c995}}', '{{bar:2:#8ab4f8}}'], a=[1, 0, 2])

# 順序與位置：上下、前後、從右邊數
u = U['u3']
SH = '🍎,🍌,🍇;🐶,🐱,🐰;🚗,🚌,🚲'
ch3(u, f'看架子回答：{{{{shelf:{SH}}}}}🐱 的上面是什麼？', '🍌', ['🚌', '🐶'])
ch3(u, f'看架子回答：{{{{shelf:{SH}}}}}🐱 的下面是什麼？', '🚌', ['🍌', '🐰'])
ch3(u, f'看架子回答：{{{{shelf:{SH}}}}}最下面一層，從左邊數來第 3 個是什麼？', '🚲', ['🚗', '🐰'])
add(u, type='fill', q=f'看架子回答：{{{{shelf:{SH}}}}}🍇 在從上面數來第 {{}} 層', a=[1])
add(u, type='fill', q='小朋友排成一排，〈主角〉前面有 2 個人，後面有 3 個人，這一排一共有 {} 個人。', a=[6])
add(u, type='fill', q='小明排第 4 個，小美排在小明後面，中間隔 1 個人，小美排第 {} 個。', a=[6])
add(u, type='fill', q='{{row:🐶,🐱,🐰,🐻,🐼}}🐱 從左邊數來是第 2 個，從右邊數來是第 {} 個', a=[4])

# 分與合：分合圖
u = U['u4']
for t, l, r, ans in [(8, 3, '□', 5), (9, '□', 4, 5), ('□', 4, 3, 7), (10, 6, '□', 4)]:
    add(u, type='fill', q=f'看分合圖：{{{{split:{t}:{l}:{r}}}}}? 是 {{}}', a=[ans])
ch3(u, '哪一組合起來是 10？', '6 和 4', ['5 和 4', '3 和 6'])
add(u, type='fill', q='10 可以分成 3 和 {}，也可以分成 8 和 {}', a=[7, 2])
add(u, type='fill', q='{{pics:🍓:9}}9 顆草莓放在兩個盤子，一個盤子 6 顆，另一個盤子 {} 顆', a=[3])

# 認識形狀：立體形狀圖、規律、拼成的圖
u = U['u5']
ch3(u, '哪一個是球？', '{{solid:ball}}', ['{{solid:cyl}}', '{{solid:box}}'])
ch3(u, '哪一個的形狀和罐頭 🥫 一樣？', '{{solid:cyl}}', ['{{solid:ball}}', '{{solid:cube}}'])
ch3(u, '哪一個像箱子 📦 的形狀？', '{{solid:box}}', ['{{solid:ball}}', '{{solid:cyl}}'])
for seq, nxt, wr in [('circle,square,circle,square,circle', 'square', ['circle', 'triangle']),
                     ('triangle,triangle,circle,triangle,triangle', 'circle', ['triangle', 'square'])]:
    opts = sh3([nxt] + wr)
    add(u, type='choice', q=f'照規律，下一個是哪一個圖形？{{{{shapes:{seq}}}}}', opts=[f'{{{{shape:{k}}}}}' for k in opts], a=opts.index(nxt))
add(u, type='fill', q='這個圖用了幾個三角形？{{fig:rocket}}有 {} 個', a=[3])
add(u, type='fill', q='這個圖用了幾個圓形？{{fig:robot}}有 {} 個', a=[2])
ch3(u, '哪一個圖形有 3 個角？', '{{shape:triangle}}', ['{{shape:square}}', '{{shape:circle}}'])
add(u, type='tf', q='長方形有 4 個角。', a=True)

# 加法：看圖寫算式、加 0、交換
u = U['u6']
for e, a_, b_, un in [('🐟', 5, 3, '條'), ('🌷', 6, 4, '朵'), ('🐥', 2, 7, '隻')]:
    add(u, type='write', q=f'看圖寫加法算式：\n{{{{pics:{e}:{a_}}}}} 和 {{{{pics:{e}:{b_}}}}}\n合起來有幾{un}？請寫算式和答案。', a=a_ + b_, op='+', unit=un)
add(u, type='tf', q='任何數加 0，答案還是原來的數。', a=True)
add(u, type='fill', q='5 + 2 = 2 + {}', a=[5], big=True)
ch3(u, '哪一個算式的答案和 4 + 5 一樣？', '6 + 3', ['4 + 4', '5 + 5'])

# 減法：看圖寫算式、比多少、減 0、減自己
u = U['u7']
add(u, type='write', q='看圖寫減法算式：\n有 {{pics:🍪:8}}\n吃掉了 {{pics:🍪:3}}\n還剩幾塊？請寫算式和答案。', a=5, op='-', unit='塊')
add(u, type='write', q='看圖寫減法算式：\n有 {{pics:🎈:9}}\n飛走了 {{pics:🎈:4}}\n還剩幾個？請寫算式和答案。', a=5, op='-', unit='個')
add(u, type='write', q='{{pics:🐥:7}}\n{{pics:🐸:4}}\n🐥 比 🐸 多幾隻？請寫算式和答案。', a=3, op='-', unit='隻')
add(u, type='write', q='{{pics:🍎:3}}\n{{pics:🍊:8}}\n🍎 比 🍊 少幾顆？請寫算式和答案。', a=5, op='-', unit='顆')
add(u, type='tf', q='一個數減掉自己，答案是 0。', a=True)
add(u, type='fill', q='8 - {} = 8', a=[0], big=True)

# 數到30：數線、一包 10 個、介於中間
u = U['u8']
add(u, type='fill', q='數線上的 A 和 B 是多少？{{nline:0:30:5:A=12,B=27}}A 是 {}，B 是 {}', a=[12, 27])
add(u, type='fill', q='一包有 10 顆。{{packs:🍬:2:6}}一共有 {} 顆', a=[26])
add(u, type='fill', q='比 19 大、比 22 小的數有 20 和 {}', a=[21])
ch3(u, '哪一個數在 18 和 21 中間？', '19', ['17', '22'])
add(u, type='fill', q='3 個十是 {}', a=[30])

# 認識時鐘：事情先後、半點的短針
u = U['u9']
add(u, type='order', q='早上的事情，先做的排前面，依序點一點', items=['🪥 刷牙', '🌅 起床', '🎒 上學', '🍳 吃早餐'], a=[1, 0, 3, 2])
ch3(u, '6 點半的時候，短針指在哪裡？', '6 和 7 的中間', ['剛好指著 6', '剛好指著 7'])
ch3(u, '哪一個時鐘是 11 點半？', '{{clock:11:30}}', ['{{clock:11:0}}', '{{clock:10:30}}'])
add(u, type='tf', q='長針比短針長。', a=True)

# 總複習：填 + 或 -、看算式選故事
u = U['u10']
for a_, b_, op in [(6, 3, '+'), (8, 5, '-'), (10, 4, '-')]:
    v = a_ + b_ if op == '+' else a_ - b_
    add(u, type='choice', q=f'{a_} ○ {b_} = {v}，○ 裡要填什麼？', opts=['+', '-'], a=0 if op == '+' else 1, big=True)
ch3(u, '哪一個故事可以用 7 - 2 = 5 來算？', '有 7 顆糖，吃掉 2 顆', ['有 7 顆糖，又買了 2 顆'])
ch3(u, '哪一個故事可以用 4 + 3 = 7 來算？', '有 4 隻鳥，又飛來 3 隻', ['有 4 隻鳥，飛走了 3 隻'])
add(u, type='choice', q='比大小：3 + 4 ○ 9 - 2', opts=['>', '<', '='], a=2, big=True)

# ---------- 連連看、畫圖題、是非題補充與題型比例（2026-12-04 新增；獨立亂數，舊題目與題號不變）----------
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qtypes as QT
r4 = random.Random(20261205)
MK = QT.Maker(add, r4, PEOPLE)
def mt(u, q, left, right):
    add(u, type='match', q=q, left=[str(x) for x in left], right=[str(x) for x in right], a=list(range(len(left))))
def tf(u, q, a):
    add(u, type='tf', q=q, a=a)
def g10(op):   # 10 以內
    if op == '+':
        a = r4.randint(1, 7); return a, r4.randint(1, 10 - a)
    a = r4.randint(4, 10); return a, r4.randint(1, a - 1)

u = U['u1']; u['mix'] = QT.MIX_NUM
mt(u, '連連看：數一數，和數字配一配', ['{{pics:🐶:2}}', '{{pics:🐱:5}}', '{{pics:🐰:7}}', '{{pics:🐻:9}}'], [2, 5, 7, 9])
mt(u, '連連看：數字和國字配一配', [4, 8, 6, 10], ['四', '八', '六', '十'])
mt(u, '連連看：十格框裡有幾個？', ['{{tenframe:4:0}}', '{{tenframe:7:0}}', '{{tenframe:9:0}}', '{{tenframe:5:0}}'], [4, 7, 9, 5])
mt(u, '連連看：算一算是多少？', ['比 3 多 1', '比 6 少 1', '比 8 多 1', '比 2 少 1'], [4, 5, 9, 1])
MK.variants(u, MK.draw_count(3, 10), type='draw', tag='畫○')
MK.variants(u, MK.draw_count(3, 10), type='draw', tag='畫○')
MK.variants(u, MK.draw_more(2, 6), type='draw', tag='畫○')
tf(u, '8 比 6 大。', True)
tf(u, '{{pics:🍓:4}}有 5 顆。', False)
tf(u, '5 的前一個數是 4。', True)

u = U['u2']; u['mix'] = QT.MIX_CONCEPT
mt(u, '連連看：紙條有幾格長？', ['{{gridbar:3:#f28b82:8}}', '{{gridbar:5:#81c995:8}}', '{{gridbar:7:#8ab4f8:8}}'], ['3 格', '5 格', '7 格'])
mt(u, '連連看：用迴紋針量，有幾個長？', ['{{measure:3}}', '{{measure:5}}', '{{measure:2}}'], ['3 個', '5 個', '2 個'])
mt(u, '連連看：意思相反的配一對', ['高', '長', '多', '大'], ['矮', '短', '少', '小'])
tf(u, '比長短的時候，要把一端對齊。', True)
tf(u, '紅色{{gridbar:4:#f28b82:6}}藍色{{gridbar:6:#8ab4f8:6}}紅色比藍色長。', False)

u = U['u3']; u['mix'] = QT.MIX_CONCEPT
mt(u, '連連看：看這一排{{row:🐶,🐱,🐰,🐻}}', ['左邊數來第 1 個', '左邊數來第 3 個', '右邊數來第 1 個', '右邊數來第 3 個'], ['🐶', '🐰', '🐻', '🐱'])
mt(u, '連連看：意思相反的配一對', ['上', '前', '左'], ['下', '後', '右'])
mt(u, f'連連看：看架子{{{{shelf:{SH}}}}}', ['第 1 層第 2 個', '第 2 層第 3 個', '第 3 層第 1 個'], ['🍌', '🐰', '🚗'])
tf(u, '{{row:🐶,🐱,🐰,🐻,🐼}}🐰 在正中間。', True)
tf(u, '{{row:🐶,🐱,🐰,🐻,🐼}}🐶 從右邊數來是第 1 個。', False)

u = U['u4']; u['mix'] = {'match': 2, 'tf': 2, 'choice': 2, 'fill': 4}
mt(u, '連連看：合起來是 9 的配一對', [1, 4, 6, 8], [8, 5, 3, 1])
mt(u, '連連看：合起來是 8 的配一對', [2, 7, 5, 4], [6, 1, 3, 4])
mt(u, '連連看：合起來是 6 的配一對', [0, 2, 5, 3], [6, 4, 1, 3])
tf(u, '7 可以分成 3 和 4。', True)
tf(u, '9 可以分成 5 和 5。', False)
tf(u, '6 和 4 合起來是 10。', True)

u = U['u5']; u['mix'] = QT.MIX_CONCEPT
mt(u, '連連看：有幾個角？', ['{{shape:triangle}}', '{{shape:square}}', '{{shape:circle}}'], ['3 個角', '4 個角', '沒有角'])
mt(u, '連連看：東西的形狀像哪一個？', ['🎁', '🥫', '⚽'], ['{{solid:box}}', '{{solid:cyl}}', '{{solid:ball}}'])
mt(u, '連連看：會不會滾？', ['{{solid:ball}}', '{{solid:cyl}}', '{{solid:box}}'], ['怎麼放都會滾', '躺下來會滾', '不會滾'])

u = U['u6']; u['mix'] = QT.MIX_CALC
mt(u, '連連看：算式和答案', ['3 + 4', '5 + 5', '2 + 6', '1 + 2'], [7, 10, 8, 3])
mt(u, '連連看：算式和答案', ['0 + 6', '4 + 5', '2 + 2', '7 + 1'], [6, 9, 4, 8])
mt(u, '連連看：圖和算式配一配', ['{{tenframe:3:2}}', '{{tenframe:4:4}}', '{{tenframe:6:1}}'], ['3 + 2', '4 + 4', '6 + 1'])
mt(u, '連連看：答案一樣的配一對', ['2 + 5', '3 + 6', '4 + 4', '1 + 9'], ['6 + 1', '5 + 4', '7 + 1', '5 + 5'])
mt(u, '連連看：故事和算式配一配', ['有 3 隻鳥，又飛來 2 隻', '有 4 顆糖，又買了 4 顆', '2 個男生和 5 個女生'], ['3 + 2', '4 + 4', '2 + 5'])
for t in QT.DRAW_ADD: MK.draw_add(u, t, g10)
tf(u, '3 + 5 = 9', False)
tf(u, '6 + 4 = 10', True)
tf(u, '2 + 7 和 7 + 2 的答案一樣。', True)

u = U['u7']; u['mix'] = QT.MIX_CALC
mt(u, '連連看：算式和答案', ['9 - 4', '6 - 6', '8 - 2', '10 - 3'], [5, 0, 6, 7])
mt(u, '連連看：算式和答案', ['7 - 5', '10 - 1', '5 - 2', '8 - 4'], [2, 9, 3, 4])
mt(u, '連連看：答案一樣的配一對', ['9 - 3', '7 - 5', '10 - 2', '5 - 0'], ['8 - 2', '4 - 2', '9 - 1', '6 - 1'])
mt(u, '連連看：故事和算式配一配', ['有 6 顆糖，吃掉 2 顆', '有 8 隻鳥，飛走 3 隻', '有 7 個人，下車 4 個'], ['6 - 2', '8 - 3', '7 - 4'])
mt(u, '連連看：同一家的加法和減法', ['3 + 4 = 7', '2 + 6 = 8', '5 + 4 = 9'], ['7 - 4 = 3', '8 - 6 = 2', '9 - 4 = 5'])
for t in QT.DRAW_SUB: MK.draw_sub(u, t, g10)
tf(u, '9 - 5 = 4', True)
tf(u, '7 - 3 = 5', False)
tf(u, '10 - 0 = 0', False)

u = U['u8']; u['mix'] = QT.MIX_NUM
mt(u, '連連看：圖和數配一配', ['{{tens:2:3}}', '{{tens:1:7}}', '{{tens:3:0}}'], [23, 17, 30])
mt(u, '連連看：十和一', ['2 個十和 5 個一', '1 個十和 9 個一', '3 個十'], [25, 19, 30])
mt(u, '連連看：一包有 10 顆', ['{{packs:🍬:1:4}}', '{{packs:🍬:2:1}}', '{{packs:🍬:1:8}}'], [14, 21, 18])
for lo, hi in [(21, 29), (11, 19), (21, 29), (11, 29), (21, 29)]:
    MK.ring(u, lo, hi)
tf(u, '18 比 21 大。', False)
tf(u, '2 個十和 6 個一是 26。', True)
tf(u, '30 的前一個數是 29。', True)

u = U['u9']; u['mix'] = QT.MIX_CONCEPT
mt(u, '連連看：時鐘和時間', ['{{clock:4:0}}', '{{clock:7:30}}', '{{clock:11:0}}'], ['4 點', '7 點半', '11 點'])
mt(u, '連連看：時鐘和時間', ['{{clock:1:30}}', '{{clock:8:0}}', '{{clock:5:30}}'], ['1 點半', '8 點', '5 點半'])
mt(u, '連連看：什麼時候做這件事？', ['🌅 起床', '🍱 吃午餐', '🛏️ 睡覺'], ['早上 7 點', '中午 12 點', '晚上 9 點'])
tf(u, '{{clock:3:0}}是 3 點。', True)
tf(u, '{{clock:9:30}}是 9 點。', False)

u = U['u10']; u['mix'] = QT.MIX_CALC
mt(u, '連連看：算式和答案', ['4 + 5', '10 - 6', '3 + 3', '9 - 2'], [9, 4, 6, 7])
mt(u, '連連看：算一算是多少？', ['比 8 少 3', '比 4 多 5', '10 和 0 合起來', '7 減掉 7'], [5, 9, 10, 0])
mt(u, '連連看：故事和算式配一配', ['有 5 隻鴨，又游來 3 隻', '有 9 顆球，送走 4 顆', '有 6 個男生和 2 個女生'], ['5 + 3', '9 - 4', '6 + 2'])
MK.draw_add(u, QT.DRAW_ADD[0], g10)
MK.draw_sub(u, QT.DRAW_SUB[1], g10)
MK.draw_add(u, QT.DRAW_ADD[4], g10)
tf(u, '5 + 4 = 10 - 1', True)
tf(u, '有 8 顆糖，吃掉 3 顆，要用加法算。', False)
QT.check(units)

data = {'title': '一年級上學期', 'units': units}
out = os.path.join(os.path.dirname(__file__), '..', 'data', 'g1a.js')
with open(out, 'w', encoding='utf-8') as f:
    f.write('/* 一年級上學期題庫。可以直接編輯：每題要有不重複的 id。\n')
    f.write('   題型 type：tf 是非、choice 選擇、fill 填空（{} 是要填的格子）、match 連連看、order 排順序、write 手寫算式\n')
    f.write('   圖示：{{pics:🍎:5}} {{clock:3:30}} {{bar:長度:顏色}} {{shape:triangle}} {{row:🐶,🐱}} {{tens:2:3}} {{measure:4}} */\n')
    f.write('window.QBANK = window.QBANK || {};\nwindow.QBANK["1a"] = ')
    f.write(json.dumps(data, ensure_ascii=False, indent=1))
    f.write(';\n')
print(sum(len(u['questions']) for u in units), 'questions')
