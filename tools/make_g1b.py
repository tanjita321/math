# 產生一下題庫 data/g1b.js（固定亂數種子，題號不會變）
# 題目依 108 課綱一年級（N-1-1～N-1-4、M-1-1～M-1-4、S-1-1～S-1-2、D-1-1、R-1-1）自行設計，不綁出版社。
# 題目裡的「〈主角〉」在網頁載入時換成 js/site.js 設定的名字。
# 用法：python3 tools/make_g1b.py
import json, random, os, datetime

rng = random.Random(20261203)
NV = 6  # 應用題每題準備幾組數字，練習時隨機挑一組
PEOPLE = ['〈主角〉', '小明', '小美', '妹妹', '哥哥', '姊姊', '弟弟', '阿明', '小華', '安安']
FRUITS = ['🍎', '🍊', '🍓', '🍌', '🍇', '🍒', '🍪', '🎈', '⭐', '🐟', '🌷', '🍬']

units = []
def unit(uid, title, desc):
    u = {'id': uid, 'title': title, 'desc': desc, 'questions': []}
    units.append(u)
    return u
def add(u, **q):
    q['id'] = f"1b-{u['id']}-{len(u['questions'])+1:02d}"
    u['questions'].append(q)
def shuffled(xs):
    xs = list(xs); rng.shuffle(xs); return xs
def choice_q(u, q, correct, wrongs, **kw):
    opts = shuffled([correct] + [w for w in wrongs if w != correct])
    add(u, type='choice', q=q, opts=[str(o) for o in opts], a=opts.index(correct), **kw)
def cmp_sym(x, y):
    return '>' if x > y else '<' if x < y else '='
def cmp_q(u, q, x, y):
    add(u, type='choice', q=q, opts=['>', '<', '='], a=['>', '<', '='].index(cmp_sym(x, y)), big=True)
def order_q(u, q, nums, desc=False):
    items = shuffled(nums)
    srt = sorted(nums, reverse=desc)
    add(u, type='order', q=q, items=[str(x) for x in items], a=[items.index(v) for v in srt])
def match_q(u, q, left, right):
    add(u, type='match', q=q, left=[str(x) for x in left], right=[str(x) for x in right], a=list(range(len(left))))
def two():
    return rng.sample(PEOPLE, 2)

# ---------- 應用題工具（和一上相同的做法） ----------
def with_variants(u, build, **fixed):
    vs, seen = [], set()
    while len(vs) < NV:
        v = build()
        if v['q'] in seen: continue
        seen.add(v['q']); vs.append(v)
    add(u, **fixed, **vs[0], variants=vs)

def fmt(tpl, a, b):
    n, m = two()
    return tpl.format(n=n, m=m, a=a, b=b)

def story_write(u, tpl, op, gen):
    text, unit_, tag = tpl
    def build():
        a, b = gen(op)
        return {'q': fmt(text, a, b) + '\n請寫算式和答案。', 'a': a + b if op == '+' else a - b}
    with_variants(u, build, type='write', op=op, unit=unit_, tag=tag)

def story_judge(u, tpl, op, gen):
    text, unit_, tag = tpl
    def build():
        a, b = gen(op)
        return {'q': fmt(text, a, b) + '\n這一題要用什麼方法算？'}
    with_variants(u, build, type='choice', opts=['加法 ＋', '減法 －'], a=0 if op == '+' else 1, tag=tag)

def story_pick(u, tpl, op, gen):
    text, unit_, tag = tpl
    def build():
        a, b = gen(op)
        if op == '+':
            right = f'{a} + {b} = {a + b}'
            wrong = f'{max(a, b)} - {min(a, b)} = {max(a, b) - min(a, b)}'
        else:
            right = f'{a} - {b} = {a - b}'
            wrong = f'{a} + {b} = {a + b}'
        opts = [right, wrong]; rng.shuffle(opts)
        return {'q': fmt(text, a, b) + '\n哪一個算式是對的？', 'opts': opts, 'a': opts.index(right)}
    with_variants(u, build, type='choice', big=True, tag=tag)


def chain(u, tpl, ops, gen3):
    def build():
        a, b, c, x, y = gen3(ops)
        n, m = two()
        q = tpl.replace('{a}', str(a)).replace('{b}', str(b)).replace('{c}', str(c)).replace('{n}', n).replace('{m}', m)
        return {'q': q, 'a': [x, y]}
    with_variants(u, build, type='fill', tag='連續情境')

# 數字範圍
def g_carry(op):      # 20 以內進位加法 / 退位減法
    while True:
        a, b = rng.randint(2, 9), rng.randint(2, 9)
        if a + b > 10:
            return (a, b) if op == '+' else (a + b, b)
def g_20(op):         # 20 以內（含不進位）
    while True:
        if op == '+':
            a, b = rng.randint(2, 15), rng.randint(2, 9)
            if 10 < a + b <= 20: return a, b
        else:
            a, b = rng.randint(11, 20), rng.randint(2, 9)
            if a - b >= 1: return a, b
def g_2d(op):         # 二位數加減（不進位、不退位）
    while True:
        k = rng.randint(0, 2)
        if k == 0:   # 二位數 ± 一位數
            a, b = rng.randint(21, 89), rng.randint(1, 8)
        elif k == 1: # 整十 ± 整十
            a, b = rng.randint(2, 8) * 10, rng.randint(1, 5) * 10
        else:        # 二位數 ± 整十
            a, b = rng.randint(21, 79), rng.randint(1, 5) * 10
        if op == '+' and a + b < 100 and (a % 10) + (b % 10) < 10: return a, b
        if op == '-' and a > b and (a % 10) >= (b % 10): return a, b
def g_mix(op):
    return rng.choice([g_carry, g_20, g_2d])(op)

ADD_T = [
    ('{n}有 {a} 顆彈珠，{m}又送{n} {b} 顆，{n}現在有幾顆彈珠？', '顆', '添加'),
    ('停車場有 {a} 輛車，又開進來 {b} 輛，現在停車場有幾輛車？', '輛', '添加'),
    ('池塘裡有 {a} 隻鴨子，又游來 {b} 隻，現在池塘裡有幾隻鴨子？', '隻', '添加'),
    ('{n}有 {a} 張貼紙，{m}有 {b} 張貼紙，兩個人合起來有幾張貼紙？', '張', '合起來'),
    ('花園裡有 {a} 朵紅花和 {b} 朵白花，一共有幾朵花？', '朵', '合起來'),
    ('一年一班有 {a} 個男生和 {b} 個女生，全班一共有幾個人？', '個', '合起來'),
    ('{n}上午看了 {a} 頁書，下午又看了 {b} 頁，{n}一共看了幾頁？', '頁', '先後合起來'),
    ('{n}有 {a} 枝鉛筆，{m}比{n}多 {b} 枝，{m}有幾枝鉛筆？', '枝', '比多（求多的）'),
    ('紅色緞帶長 {a} 格，藍色緞帶比紅色緞帶長 {b} 格，藍色緞帶長幾格？', '格', '比多（求多的）'),
    ('{n}吃掉 {b} 塊餅乾以後，還剩下 {a} 塊，{n}原來有幾塊餅乾？', '塊', '原來有幾個'),
    ('公車到站後下車 {b} 個人，車上還有 {a} 個人，公車原來有幾個人？', '個', '原來有幾個'),
    ('{n}的存錢筒裡有 {a} 元，媽媽又放進去 {b} 元，存錢筒裡現在有幾元？', '元', '添加'),
]
SUB_T = [
    ('盤子裡有 {a} 顆草莓，{n}吃掉 {b} 顆，盤子裡還剩幾顆？', '顆', '拿走'),
    ('樹上有 {a} 隻麻雀，飛走了 {b} 隻，樹上還剩幾隻？', '隻', '拿走'),
    ('{n}有 {a} 張色紙，送給{m} {b} 張，{n}還剩幾張？', '張', '拿走'),
    ('{n}有 {a} 元，買一個麵包花了 {b} 元，還剩幾元？', '元', '拿走'),
    ('{n}有 {a} 顆彈珠，{m}有 {b} 顆彈珠，{n}比{m}多幾顆？', '顆', '比多少'),
    ('紅色緞帶長 {a} 格，藍色緞帶長 {b} 格，藍色緞帶比紅色緞帶短幾格？', '格', '比少'),
    ('{n}有 {a} 元，{m}比{n}少 {b} 元，{m}有幾元？', '元', '比少（求少的）'),
    ('一盒蠟筆有 {a} 枝，其中 {b} 枝是新的，舊的有幾枝？', '枝', '其中一部分'),
    ('教室裡有 {a} 個小朋友，其中 {b} 個是男生，女生有幾個？', '個', '其中一部分'),
    ('{n}想要收集 {a} 張卡片，現在已經有 {b} 張，還差幾張？', '張', '還差幾個'),
    ('一本故事書有 {a} 頁，{n}已經看了 {b} 頁，還有幾頁沒看？', '頁', '還差幾個'),
    ('{n}跳繩跳了 {a} 下，{m}跳了 {b} 下，{m}比{n}少跳幾下？', '下', '比少'),
]
CHAIN_T = {
    '++': ['停車場有 {a} 輛車。\n開進來 {b} 輛，現在有 {} 輛。\n又開進來 {c} 輛，現在有 {} 輛。',
           '{n}有 {a} 顆彈珠。\n{m}送給{n} {b} 顆，現在有 {} 顆。\n阿嬤又送給{n} {c} 顆，現在有 {} 顆。'],
    '--': ['盤子裡本來有 {a} 顆糖果。\n{n}吃掉 {b} 顆，剩下 {} 顆。\n{m}又吃掉 {c} 顆，剩下 {} 顆。',
           '{n}有 {a} 元。\n買鉛筆花了 {b} 元，剩下 {} 元。\n買橡皮擦又花了 {c} 元，剩下 {} 元。'],
    '+-': ['公車上有 {a} 個人。\n到站後上車 {b} 個人，車上有 {} 個人。\n下一站下車 {c} 個人，車上還有 {} 個人。',
           '{n}有 {a} 元。\n媽媽給{n} {b} 元，現在有 {} 元。\n買一本書花了 {c} 元，剩下 {} 元。'],
    '-+': ['樹上有 {a} 隻小鳥。\n飛走了 {b} 隻，剩下 {} 隻。\n又飛來 {c} 隻，現在有 {} 隻。',
           '冰箱裡有 {a} 瓶牛奶。\n喝掉了 {b} 瓶，剩下 {} 瓶。\n媽媽又買了 {c} 瓶放進去，現在有 {} 瓶。'],
}
def g3_20(ops):
    while True:
        a, b, c = rng.randint(3, 15), rng.randint(2, 9), rng.randint(2, 9)
        x = a + b if ops[0] == '+' else a - b
        y = x + c if ops[1] == '+' else x - c
        if 0 < x <= 20 and 0 <= y <= 20 and (x > 10 or y > 10): return a, b, c, x, y
def g3_tens(ops):
    while True:
        a, b, c = rng.randint(2, 8) * 10, rng.randint(1, 4) * 10, rng.randint(1, 4) * 10
        x = a + b if ops[0] == '+' else a - b
        y = x + c if ops[1] == '+' else x - c
        if 0 < x < 100 and 0 <= y < 100: return a, b, c, x, y

# =====================================================================
# 1 100以內的數
# =====================================================================
u = unit('u1', '100以內的數', '數到100、十位和個位、比大小')
for t, o in [(3, 6), (5, 0), (7, 4), (4, 9)]:
    add(u, type='fill', q=f'數一數，是多少？{{{{tens:{t}:{o}}}}}{t} 個十和 {o} 個一，是 {{}}', a=[t * 10 + o])
for e, t, o in [('🍬', 2, 7), ('🍪', 4, 3), ('🖍️', 3, 0)]:
    add(u, type='fill', q=f'一包有 10 個。{{{{packs:{e}:{t}:{o}}}}}一共有 {{}} 個', a=[t * 10 + o])
for n in [62, 85, 40, 97]:
    add(u, type='fill', q=f'{n} 是 {{}} 個十和 {{}} 個一', a=[n // 10, n % 10])
for n in [73, 58, 90]:
    add(u, type='fill', q=f'{n} 的十位數字是 {{}}，個位數字是 {{}}', a=[n // 10, n % 10])
add(u, type='fill', q='十位是 6、個位是 2 的數是 {}', a=[62])
add(u, type='fill', q='十位是 8、個位是 0 的數是 {}', a=[80])
add(u, type='fill', q='10 個十是 {}', a=[100])
add(u, type='fill', q='9 個十和 10 個一，合起來是 {}', a=[100])
for start in [36, 57, 95]:
    seq = list(range(start, start + 5)); k = rng.randrange(1, 5)
    add(u, type='fill', q='接著數：' + '，'.join('{}' if i == k else str(x) for i, x in enumerate(seq)), a=[seq[k]])
add(u, type='fill', q='倒著數：72，71，{}，69，68', a=[70])
add(u, type='fill', q='10 個 10 個數：20，30，{}，50，{}', a=[40, 60])
add(u, type='fill', q='5 個 5 個數：35，40，45，{}，55', a=[50])
add(u, type='fill', q='2 個 2 個數：62，64，66，{}，70', a=[68])
add(u, type='fill', q='10 個 10 個數：13，23，33，{}，53', a=[43])
add(u, type='fill', q='59 的後一個數是 {}', a=[60])
add(u, type='fill', q='80 的前一個數是 {}', a=[79])
add(u, type='fill', q='比 47 多 1 的數是 {}，比 47 少 1 的數是 {}', a=[48, 46])
add(u, type='fill', q='比 35 多 10 的數是 {}', a=[45])
add(u, type='fill', q='比 82 少 10 的數是 {}', a=[72])
add(u, type='fill', q='介於 68 和 70 中間的數是 {}', a=[69])
for start, marks in [(41, {45: 'A', 58: 'B'}), (61, {63: 'A', 77: 'B'}), (21, {30: 'A', 42: 'B'})]:
    mk = ','.join(f'{v}={k}' for v, k in marks.items())
    add(u, type='fill', q=f'這是百數表的一部分。{{{{hgrid:{start}:3:{mk}}}}}A 是 {{}}，B 是 {{}}', a=list(marks.keys()))
add(u, type='choice', q='百數表裡，45 正下方的數是哪一個？', opts=['46', '55', '35'], a=1)
add(u, type='fill', q='數線上的 A 是多少？{{nline:30:50:5:A=38}}A 是 {}', a=[38])
add(u, type='fill', q='數線上的 A 和 B 是多少？{{nline:60:80:5:A=64,B=71}}A 是 {}，B 是 {}', a=[64, 71])
for x, y in [(58, 85), (71, 69), (40, 40), (93, 39), (66, 76)]:
    cmp_q(u, f'比大小：{x} ○ {y}，○ 裡要填什麼？', x, y)
choice_q(u, '哪一個數最大？', '81', ['78', '18', '80'])
choice_q(u, '哪一個數最小？', '29', ['92', '30', '41'])
order_q(u, '從小排到大，依序點一點', [56, 65, 49, 60])
order_q(u, '從大排到小，依序點一點', [100, 37, 73, 70], desc=True)
add(u, type='tf', q='56 和 65 一樣大。', a=False)
add(u, type='tf', q='7 個十是 70。', a=True)
add(u, type='tf', q='99 的後一個數是 100。', a=True)
add(u, type='tf', q='38 的十位數字是 8。', a=False)
match_q(u, '連連看：圖和數配一配', ['{{tens:2:5}}', '{{tens:5:2}}', '{{tens:4:0}}'], ['25', '52', '40'])
choice_q(u, '哪一個數比 60 大，又比 70 小？', '64', ['59', '71', '76'])

# =====================================================================
# 2 長度
# =====================================================================
u = unit('u2', '長度', '用一樣的單位量長度、比長短、長度加減')
for n, c in [(5, '#f28b82'), (8, '#81c995'), (6, '#8ab4f8'), (9, '#fdd663')]:
    add(u, type='fill', q=f'紙條有幾格長？{{{{gridbar:{n}:{c}:10}}}}有 {{}} 格長', a=[n])
for x, y in [(7, 4), (5, 9), (8, 6)]:
    L, S = ('紅色', '藍色') if x > y else ('藍色', '紅色')
    add(u, type='fill', q=f'紅色{{{{gridbar:{x}:#f28b82:10}}}}藍色{{{{gridbar:{y}:#8ab4f8:10}}}}{L}比{S}長 {{}} 格', a=[abs(x - y)])
for x, y in [(4, 3), (5, 4)]:
    add(u, type='fill', q=f'把紅色和藍色接起來，一共有幾格長？紅色{{{{gridbar:{x}:#f28b82:10}}}}藍色{{{{gridbar:{y}:#8ab4f8:10}}}}一共 {{}} 格長', a=[x + y])
for n in [5, 8]:
    add(u, type='fill', q=f'鉛筆有幾個迴紋針長？{{{{measure:{n}}}}}大約 {{}} 個迴紋針長', a=[n])
add(u, type='choice', q='用橡皮擦量書桌，有 8 個橡皮擦長；用鉛筆量，只有 3 枝鉛筆長。為什麼數字不一樣？',
    opts=['橡皮擦和鉛筆一樣長', '鉛筆比橡皮擦長，量到的數字比較少', '書桌變短了'], a=1)
add(u, type='choice', q='小明用迴紋針量，小美用橡皮擦量，兩個人量到的數字可以直接比長短嗎？', opts=['可以', '不可以，要用一樣的東西量'], a=1)
add(u, type='choice', q='桌子比繩子長，椅子比繩子短，桌子和椅子哪一個比較長？', opts=['桌子', '椅子', '一樣長'], a=0)
add(u, type='choice', q='紅筆比藍筆長，藍筆比綠筆長，哪一枝最長？', opts=['紅筆', '藍筆', '綠筆'], a=0)
add(u, type='choice', q='哥哥比爸爸矮，〈主角〉比哥哥矮，誰最矮？', opts=['爸爸', '哥哥', '〈主角〉'], a=2)
add(u, type='choice', q='桌子和門沒辦法搬到一起，要怎麼比哪一個比較長？', opts=['用一條繩子分別量一量', '隨便猜一猜', '不能比'], a=0)
add(u, type='choice', q='用一樣的方格量，哪一條最短？', opts=['{{gridbar:6:#f28b82:9}}', '{{gridbar:4:#81c995:9}}', '{{gridbar:7:#fdd663:9}}'], a=1, col=True)
add(u, type='order', q='從長排到短，依序點一點', items=['{{gridbar:5:#f28b82:9}}', '{{gridbar:8:#81c995:9}}', '{{gridbar:3:#8ab4f8:9}}'], a=[1, 0, 2])
add(u, type='tf', q='量長度的時候，要從東西的一端開始，中間不可以有縫。', a=True)
add(u, type='tf', q='用大迴紋針量和用小迴紋針量，同一枝鉛筆量到的數字一定一樣。', a=False)
add(u, type='tf', q='{{bar:6:#f28b82}}{{bar:4:#8ab4f8}}紅色比藍色長。', a=True)
add(u, type='fill', q='小華用鉛筆盒量桌子，量了 5 個鉛筆盒，還多出一點點。桌子大約是 {} 個鉛筆盒長多一點。', a=[5])
LEN_ADD = [('紅色緞帶長 {a} 格，藍色緞帶長 {b} 格，兩條接起來一共長幾格？', '格', '接起來'),
           ('{n}的鉛筆有 {a} 個迴紋針長，{m}的鉛筆比{n}的長 {b} 個迴紋針，{m}的鉛筆有幾個迴紋針長？', '個', '比多（求多的）')]
LEN_SUB = [('一條繩子長 {a} 格，剪掉 {b} 格，還剩幾格？', '格', '拿走'),
           ('黃色紙條長 {a} 格，綠色紙條長 {b} 格，黃色紙條比綠色紙條長幾格？', '格', '比多少')]
g_len = lambda op: (lambda a, b: (a, b) if op == '+' else (a + b, b))(rng.randint(3, 9), rng.randint(2, 8))
for t in LEN_ADD: story_write(u, t, '+', g_len)
for t in LEN_SUB: story_write(u, t, '-', g_len)

# =====================================================================
# 3 20以內的加法（進位）
# =====================================================================
u = unit('u3', '20以內的加法', '湊十、進位加法、看題目列算式')
for a, b in [(9, 4), (8, 5), (7, 6)]:
    add(u, type='fill', q=f'看十格框算算看：{{{{tenframe:{a}:{b}}}}}{a} + {b} = {{}}', a=[a + b])
for a, b in [(8, 5), (9, 7), (7, 5)]:
    need = 10 - a
    add(u, type='fill', q=f'用湊十算 {a} + {b}：\n把 {b} 分成 {need} 和 {{}}，\n{a} + {need} = 10，\n10 + {{}} = {{}}', a=[b - need, b - need, a + b])
add(u, type='fill', q='10 + 7 = {}', a=[17], big=True)
add(u, type='fill', q='10 + 9 = {}', a=[19], big=True)
used = set()
while len(used) < 10:
    a, b = g_carry('+')
    if (a, b) in used: continue
    used.add((a, b))
    add(u, type='fill', q=f'{a} + {b} = {{}}', a=[a + b], big=True)
for a, s in [(7, 15), (9, 12), (6, 13)]:
    add(u, type='fill', q=f'{a} + {{}} = {s}', a=[s - a], big=True)
add(u, type='fill', q='{} + 8 = 16', a=[8], big=True)
add(u, type='tf', q='9 + 6 = 6 + 9', a=True)
add(u, type='tf', q='8 + 7 = 14', a=False)
choice_q(u, '哪一題的答案是 13？', '6 + 7', ['5 + 7', '9 + 5'])
choice_q(u, '哪一個算式的答案和 9 + 5 一樣？', '8 + 6', ['9 + 4', '7 + 8'])
match_q(u, '連連看：算式和答案', ['9 + 2', '6 + 6', '8 + 9', '7 + 7'], ['11', '12', '17', '14'])
cmp_q(u, '比大小：8 + 6 ○ 13', 14, 13)
cmp_q(u, '比大小：7 + 9 ○ 9 + 7', 16, 16)
cmp_q(u, '比大小：5 + 6 ○ 12', 11, 12)
add(u, type='fill', q='{{pics:🐥:9}} 和 {{pics:🐥:3}} 合起來，一共有 {} 隻', a=[12])
for t in ADD_T: story_write(u, t, '+', g_carry)
for t in rng.sample(ADD_T, 3): story_pick(u, t, '+', g_carry)
for t in CHAIN_T['++']: chain(u, t, '++', g3_20)

# =====================================================================
# 4 圖形與形體
# =====================================================================
u = unit('u4', '圖形與形體', '立體形體、堆積木、圖形拼排與規律')
SOL = [('ball', '球'), ('cyl', '圓柱'), ('cube', '正方體'), ('box', '長方體')]
for key, name in SOL:
    others = [k for k, _ in SOL if k != key]
    opts = shuffled([key] + rng.sample(others, 2))
    add(u, type='choice', q=f'哪一個是{name}？', opts=[f'{{{{solid:{k}}}}}' for k in opts], a=opts.index(key))
match_q(u, '連連看：東西的形狀像哪一個？', ['⚽', '🥫', '🎲', '📦'], ['{{solid:ball}}', '{{solid:cyl}}', '{{solid:cube}}', '{{solid:box}}'])
choice_q(u, '哪一個放在斜坡上最容易滾下去？', '{{solid:ball}}', ['{{solid:cube}}', '{{solid:box}}'])
choice_q(u, '哪一個可以疊得最穩、最高？', '{{solid:cube}}', ['{{solid:ball}}', '{{solid:cyl}}'])
choice_q(u, '用哪一個的底面描下來，會描出圓形？', '{{solid:cyl}}', ['{{solid:cube}}', '{{solid:box}}'])
choice_q(u, '正方體的每一面都是什麼形狀？', '正方形', ['圓形', '三角形'])
add(u, type='tf', q='圓柱躺下來可以滾動。', a=True)
add(u, type='tf', q='球有平平的面。', a=False)
add(u, type='tf', q='長方體有 6 個面。', a=True)
for hs in ['3,2,1', '2,4,2', '1,3,3,2', '4,1,2']:
    add(u, type='fill', q=f'一共有幾個積木？{{{{cubes:{hs}}}}}有 {{}} 個', a=[sum(map(int, hs.split(',')))])
add(u, type='choice', q='哪一堆積木比較多？', opts=['{{cubes:3,3}}', '{{cubes:2,2,1}}'], a=0)
FIG = {'house': {'triangle': 1, 'square': 2, 'rect': 1, 'circle': 1},
       'rocket': {'triangle': 3, 'square': 0, 'rect': 1, 'circle': 2},
       'robot': {'triangle': 1, 'square': 1, 'rect': 5, 'circle': 2}}
NM = {'triangle': '三角形', 'circle': '圓形', 'rect': '長方形', 'square': '正方形'}
for fig, kinds in [('house', ['triangle', 'square']), ('rocket', ['triangle', 'circle']), ('robot', ['rect', 'circle'])]:
    add(u, type='fill', q=f'這個圖用了幾個{NM[kinds[0]]}、幾個{NM[kinds[1]]}？{{{{fig:{fig}}}}}{NM[kinds[0]]} {{}} 個，{NM[kinds[1]]} {{}} 個',
        a=[FIG[fig][kinds[0]], FIG[fig][kinds[1]]])
choice_q(u, '一張正方形的紙 {{shape:square}} 從一個角剪到對面的角，會變成 2 個什麼形狀？', '三角形', ['圓形', '正方形'])
add(u, type='tf', q='4 個一樣大的小正方形，可以拼成 1 個大正方形。', a=True)
add(u, type='tf', q='2 個一樣大的正方形並排，可以拼成 1 個長方形。', a=True)
for seq, nxt, wr in [('triangle,circle,triangle,circle,triangle', 'circle', ['triangle', 'square']),
                     ('square,square,triangle,square,square', 'triangle', ['square', 'circle']),
                     ('circle,rect,rect,circle,rect', 'rect', ['circle', 'triangle'])]:
    opts = shuffled([nxt] + wr)
    add(u, type='choice', q=f'照規律，下一個是哪一個圖形？{{{{shapes:{seq}}}}}', opts=[f'{{{{shape:{k}}}}}' for k in opts], a=opts.index(nxt))
add(u, type='fill', q='三角形有 {} 個角，長方形有 {} 個角。', a=[3, 4])
add(u, type='fill', q='有幾個正方形？{{shapes:square,rect,square,triangle,square,circle,square}}有 {} 個', a=[4])

# =====================================================================
# 5 20以內的減法（退位）
# =====================================================================
u = unit('u5', '20以內的減法', '退位減法、加減關係、看題目列算式')
add(u, type='fill', q='{{tenframe:10:3}}有 13 個，拿走 5 個，剩下 {} 個。', a=[8])
add(u, type='fill', q='{{tenframe:10:5}}有 15 個，拿走 7 個，剩下 {} 個。', a=[8])
for a, b in [(13, 5), (16, 9), (12, 7)]:
    add(u, type='fill', q=f'用「先拿十」算 {a} - {b}：\n先算 10 - {b} = {{}}，\n再加上 {a - 10}，答案是 {{}}', a=[10 - b, a - b])
for a, b in [(14, 6), (11, 3)]:
    o = a - 10
    add(u, type='fill', q=f'用「連減」算 {a} - {b}：\n先減 {o} 得到 10，再減 {{}}，答案是 {{}}', a=[b - o, a - b])
used = set()
while len(used) < 10:
    a, b = g_carry('-')
    if (a, b) in used: continue
    used.add((a, b))
    add(u, type='fill', q=f'{a} - {b} = {{}}', a=[a - b], big=True)
add(u, type='fill', q='15 - {} = 8', a=[7], big=True)
add(u, type='fill', q='{} - 6 = 7', a=[13], big=True)
add(u, type='fill', q='因為 8 + 5 = 13，所以 13 - 5 = {}，13 - 8 = {}', a=[8, 5])
add(u, type='fill', q='因為 9 + 7 = 16，所以 16 - 7 = {}', a=[9])
add(u, type='tf', q='17 - 9 = 8', a=True)
add(u, type='tf', q='12 - 5 = 8', a=False)
choice_q(u, '哪一題的答案是 6？', '14 - 8', ['13 - 6', '15 - 8'])
match_q(u, '連連看：算式和答案', ['11 - 2', '15 - 7', '12 - 8', '16 - 9'], ['9', '8', '4', '7'])
cmp_q(u, '比大小：14 - 6 ○ 7', 8, 7)
cmp_q(u, '比大小：11 - 5 ○ 13 - 7', 6, 6)
add(u, type='fill', q='{{pics:🎈:12}}12 個氣球破了 4 個，還剩 {} 個。', a=[8])
add(u, type='fill', q='{{pics:🐰:11}}{{pics:🥕:7}}兔子比紅蘿蔔多 {} 個。', a=[4])
for t in SUB_T: story_write(u, t, '-', g_carry)
for t in rng.sample(SUB_T, 3): story_pick(u, t, '-', g_carry)
for t in CHAIN_T['--']: chain(u, t, '--', g3_20)

# =====================================================================
# 6 二位數的加減
# =====================================================================
u = unit('u6', '二位數的加減', '整十的加減、二位數加減一位數（不進位、不退位）')
for a, b in [(30, 20), (50, 40), (60, 30)]:
    add(u, type='fill', q=f'{a} + {b} = {{}}', a=[a + b], big=True)
for a, b in [(70, 40), (90, 60), (80, 50)]:
    add(u, type='fill', q=f'{a} - {b} = {{}}', a=[a - b], big=True)
add(u, type='fill', q='{{tens:3:0}}3 個十加 2 個十，是 {} 個十，就是 {}', a=[5, 50])
add(u, type='fill', q='{{tens:3:4}}34 再加 5 個一，是 {}', a=[39])
add(u, type='fill', q='{{tens:4:7}}47 拿走 3 個一，是 {}', a=[44])
add(u, type='fill', q='{{tens:2:6}}26 再加 2 個十，是 {}', a=[46])
for a, b in [(34, 5), (52, 6), (81, 7), (40, 8)]:
    add(u, type='fill', q=f'{a} + {b} = {{}}', a=[a + b], big=True)
for a, b in [(48, 6), (79, 4), (65, 5), (37, 2)]:
    add(u, type='fill', q=f'{a} - {b} = {{}}', a=[a - b], big=True)
for a, b, op in [(35, 20, '+'), (68, 30, '-'), (21, 40, '+'), (94, 50, '-')]:
    add(u, type='fill', q=f'{a} {op} {b} = {{}}', a=[a + b if op == '+' else a - b], big=True)
add(u, type='fill', q='40 + {} = 47', a=[7], big=True)
add(u, type='fill', q='56 - {} = 50', a=[6], big=True)
add(u, type='tf', q='43 + 5 = 93', a=False)
add(u, type='tf', q='60 + 30 = 90', a=True)
choice_q(u, '哪一題的答案是 58？', '50 + 8', ['5 + 8', '60 - 8'])
match_q(u, '連連看：算式和答案', ['20 + 70', '45 + 3', '99 - 5', '86 - 40'], ['90', '48', '94', '46'])
cmp_q(u, '比大小：32 + 6 ○ 40', 38, 40)
cmp_q(u, '比大小：75 - 20 ○ 50', 55, 50)
TD_ADD = [('一盒鉛筆有 10 枝，{n}有 {a} 枝，又買了 {b} 枝，現在有幾枝？', '枝', '添加'),
          ('{n}有 {a} 元，阿嬤又給{n} {b} 元，{n}現在有幾元？', '元', '添加'),
          ('一年一班有 {a} 本故事書，一年二班有 {b} 本，兩班一共有幾本？', '本', '合起來'),
          ('{n}收集了 {a} 張卡片，{m}比{n}多 {b} 張，{m}收集了幾張？', '張', '比多（求多的）')]
TD_SUB = [('圖書館有 {a} 本繪本，借出去 {b} 本，還剩幾本？', '本', '拿走'),
          ('{n}有 {a} 元，買玩具花了 {b} 元，還剩幾元？', '元', '拿走'),
          ('果園裡有 {a} 棵蘋果樹，{b} 棵橘子樹，蘋果樹比橘子樹多幾棵？', '棵', '比多少'),
          ('一桶有 {a} 顆球，其中 {b} 顆是藍色的，其他顏色的有幾顆？', '顆', '其中一部分')]
for t in TD_ADD: story_write(u, t, '+', g_2d)
for t in TD_SUB: story_write(u, t, '-', g_2d)
mixed = [(t, '+') for t in TD_ADD] + [(t, '-') for t in TD_SUB]
rng.shuffle(mixed)
for t, op in mixed[:4]: story_judge(u, t, op, g_2d)
chain(u, CHAIN_T['+-'][1], '+-', g3_tens)
chain(u, '圖書館有 {a} 本書。\n借出去 {b} 本，剩下 {} 本。\n又買了 {c} 本新書，現在有 {} 本。', '-+', g3_tens)

# =====================================================================
# 7 認識錢幣
# =====================================================================
u = unit('u7', '認識錢幣', '1元、5元、10元、50元、100元，數錢、換錢、付錢、找錢')
for v in [1, 5, 10, 50, 100]:
    wr = [x for x in [1, 5, 10, 50, 100] if x != v]
    choice_q(u, f'這是幾元？{{{{coins:{v}}}}}', f'{v} 元', [f'{x} 元' for x in rng.sample(wr, 2)])
for cs in ['10,10,5,1,1', '50,10,5', '10,10,10,1,1,1', '50,10,10,5,1', '100,50,10', '5,5,5,1,1']:
    add(u, type='fill', q=f'一共是多少錢？{{{{coins:{cs}}}}}一共 {{}} 元', a=[sum(map(int, cs.split(',')))])
add(u, type='fill', q='1 個 10 元可以換 {} 個 1 元。', a=[10])
add(u, type='fill', q='1 個 10 元可以換 {} 個 5 元。', a=[2])
add(u, type='fill', q='1 個 50 元可以換 {} 個 10 元。', a=[5])
add(u, type='fill', q='1 張 100 元可以換 {} 個 50 元，也可以換 {} 個 10 元。', a=[2, 10])
add(u, type='fill', q='1 個 5 元可以換 {} 個 1 元。', a=[5])
for price, right, wrongs in [(23, '10,10,1,1,1', ['10,10,5', '10,5,5,1']), (36, '10,10,10,5,1', ['10,10,5,5,1', '50']), (65, '50,10,5', ['50,5,5', '10,10,10,10,10'])]:
    opts = shuffled([right] + wrongs)
    add(u, type='choice', q=f'一個東西 {price} 元，哪一組錢剛好可以付？', opts=[f'{{{{coins:{c}}}}}' for c in opts], a=opts.index(right), col=True)
for price, right, wrongs in [(16, '10,5,1', ['5,5,5,1', '10,1,1,1,1,1,1']), (60, '50,10', ['10,10,10,10,10,10', '50,5,5'])]:
    opts = shuffled([right] + wrongs)
    add(u, type='choice', q=f'付 {price} 元，用最少個錢幣的是哪一組？', opts=[f'{{{{coins:{c}}}}}' for c in opts], a=opts.index(right), col=True)
add(u, type='choice', q='哪一邊的錢比較多？', opts=['{{coins:10,10,10}}', '{{coins:5,5,5,5,1}}'], a=0, col=True)
add(u, type='choice', q='哪一邊的錢比較多？', opts=['{{coins:1,1,1,1,1,1}}', '{{coins:10}}'], a=1, col=True)
add(u, type='tf', q='〈主角〉有 {{coins:10,10,5}}，夠買一顆 30 元的球。', a=False)
add(u, type='tf', q='〈主角〉有 {{coins:50,1,1}}，夠買一本 45 元的書。', a=True)
add(u, type='tf', q='5 個 1 元和 1 個 5 元一樣多。', a=True)
add(u, type='fill', q='拿 10 元買 7 元的橡皮擦，可以找回 {} 元。', a=[3])
add(u, type='fill', q='拿 50 元買 40 元的筆記本，可以找回 {} 元。', a=[10])
add(u, type='fill', q='拿 20 元買 14 元的鉛筆，可以找回 {} 元。', a=[6])
add(u, type='fill', q='拿 100 元買 60 元的便當，可以找回 {} 元。', a=[40])
MONEY_ADD = [('一枝鉛筆 {a} 元，一個橡皮擦 {b} 元，兩樣一起買要付幾元？', '元', '合起來'),
             ('{n}有 {a} 元，爸爸又給{n} {b} 元，{n}現在有幾元？', '元', '添加'),
             ('一個麵包 {a} 元，一瓶牛奶比麵包貴 {b} 元，一瓶牛奶幾元？', '元', '比多（求多的）')]
MONEY_SUB = [('{n}有 {a} 元，買一個 {b} 元的玩具後，還剩幾元？', '元', '拿走'),
             ('一本書 {a} 元，一枝筆 {b} 元，書比筆貴幾元？', '元', '比多少'),
             ('一盒蠟筆 {a} 元，{n}已經存了 {b} 元，還差幾元才夠買？', '元', '還差幾個')]
g_money = lambda op: rng.choice([g_carry, g_2d])(op)
for t in MONEY_ADD: story_write(u, t, '+', g_money)
for t in MONEY_SUB: story_write(u, t, '-', g_money)
chain(u, CHAIN_T['+-'][1], '+-', g3_tens)
chain(u, CHAIN_T['--'][1], '--', g3_tens)

# =====================================================================
# 8 時間與日期
# =====================================================================
u = unit('u8', '時間與日期', '月曆、星期、昨天今天明天、上午下午、整點半點')
WK = '日一二三四五六'
def wday(m, d):  # 星期幾（0=星期日）
    return (datetime.date(2027, m, d).weekday() + 1) % 7
def mdays(m):
    return (datetime.date(2027, m + 1, 1) - datetime.timedelta(days=1)).day
add(u, type='fill', q='看月曆回答：{{cal:2027:3:}}3 月有 {} 天。', a=[mdays(3)])
d = 10
choice_q(u, f'看月曆回答：{{{{cal:2027:3:{d}}}}}3 月 {d} 日是星期幾？', f'星期{WK[wday(3, d)]}', [f'星期{WK[(wday(3, d) + k) % 7]}' for k in (1, 6)])
add(u, type='fill', q='看月曆回答：{{cal:2027:4:}}4 月有 {} 個星期六。', a=[sum(1 for d in range(1, 31) if wday(4, d) == 6)])
add(u, type='fill', q='看月曆回答：{{cal:2027:4:8}}4 月 8 日再過 7 天，是 4 月 {} 日。', a=[15])
add(u, type='fill', q='看月曆回答：{{cal:2027:5:20}}圈起來的是 5 月 {} 日，它的前一天是 5 月 {} 日。', a=[20, 19])
fs = [d for d in range(1, 31) if wday(5, d) == 3]
add(u, type='fill', q='看月曆回答：{{cal:2027:5:}}5 月的第一個星期三是 5 月 {} 日。', a=[fs[0]])
add(u, type='fill', q='一個星期有 {} 天。', a=[7])
add(u, type='fill', q='一年有 {} 個月。', a=[12])
choice_q(u, '星期三的後一天是星期幾？', '星期四', ['星期二', '星期五'])
choice_q(u, '星期一的前一天是星期幾？', '星期日', ['星期二', '星期六'])
add(u, type='fill', q='今天是 5 月 8 日，明天是 5 月 {} 日，昨天是 5 月 {} 日。', a=[9, 7])
add(u, type='fill', q='今天是 6 月 15 日，後天是 6 月 {} 日。', a=[17])
choice_q(u, '今天是星期五，明天是星期幾？', '星期六', ['星期四', '星期日'])
choice_q(u, '今天是星期二，昨天是星期幾？', '星期一', ['星期三', '星期日'])
choice_q(u, '早上起床吃早餐，大多是在什麼時候？', '上午', ['下午', '晚上'])
choice_q(u, '下課回家寫功課，太陽還沒下山，是什麼時候？', '下午', ['上午', '半夜'])
add(u, type='order', q='一天中，先做的排前面，依序點一點', items=['🛏️ 睡覺', '🍱 吃午餐', '🌅 起床', '🎒 放學回家'], a=[2, 1, 3, 0])
add(u, type='order', q='依照時間先後，依序點一點', items=['下午 3 點', '上午 8 點', '晚上 9 點', '中午 12 點'], a=[1, 3, 0, 2])
for h, m in [(7, 0), (4, 30), (12, 0), (9, 30)]:
    lab = lambda h, m: f'{h} 點' if m == 0 else f'{h} 點半'
    choice_q(u, f'時鐘上是幾點？{{{{clock:{h}:{m}}}}}', lab(h, m), [lab(h % 12 + 1, m), lab(h, 30 - m)])
add(u, type='choice', q='〈主角〉上午 7 點半出門上學，哪一個時鐘是 7 點半？', opts=['{{clock:7:30}}', '{{clock:6:30}}', '{{clock:7:0}}'], a=0)
add(u, type='tf', q='時鐘的短針指著 4，長針指著 12，是 4 點。', a=True)
add(u, type='tf', q='3 點半的時候，短針指在 3 和 4 的中間。', a=True)
add(u, type='tf', q='星期日的下一天是星期六。', a=False)
match_q(u, '連連看：時鐘和時間', ['{{clock:2:0}}', '{{clock:10:30}}', '{{clock:6:0}}'], ['2 點', '10 點半', '6 點'])

# =====================================================================
# 9 分類與統計
# =====================================================================
u = unit('u9', '分類與統計', '分類、數一數、看統計表和統計圖')
for opts, odd in [(['🍎', '🍌', '🐶', '🍇'], '🐶'), (['🚗', '🚌', '🚲', '🍓'], '🍓'), (['✏️', '📏', '🐟', '📕'], '🐟'), (['🐱', '🐰', '🐻', '🚀'], '🚀')]:
    add(u, type='choice', q='哪一個和其他的不是同一類？', opts=opts, a=opts.index(odd))
it = ['🍎', '🍌', '🍎', '🍇', '🍌', '🍎', '🍇', '🍎', '🍌']
add(u, type='fill', q=f'數一數：{{{{items:{",".join(it)}}}}}🍎 有 {{}} 個，🍌 有 {{}} 個，🍇 有 {{}} 個', a=[it.count('🍎'), it.count('🍌'), it.count('🍇')])
it = ['🐶', '🐱', '🐶', '🐶', '🐰', '🐱', '🐶', '🐰', '🐱', '🐶']
add(u, type='fill', q=f'數一數：{{{{items:{",".join(it)}}}}}🐶 有 {{}} 隻，🐱 有 {{}} 隻，🐰 有 {{}} 隻', a=[it.count('🐶'), it.count('🐱'), it.count('🐰')])
sh = 'triangle,circle,square,circle,triangle,circle,square,circle'
add(u, type='fill', q=f'依照形狀分一分：{{{{shapes:{sh}}}}}圓形有 {{}} 個，三角形有 {{}} 個', a=[sh.split(',').count('circle'), sh.split(',').count('triangle')])
add(u, type='choice', q='第一堆：{{items:🔴,🍎,🍓}}\n第二堆：{{items:🔵,🐳,💙}}\n這是依照什麼分的？', opts=['顏色', '大小', '形狀'], a=0)
add(u, type='choice', q='第一堆：{{items:🍎,🍌,🍇}}\n第二堆：{{items:🚗,🚌,🚲}}\n這是依照什麼分的？', opts=['顏色', '是不是可以吃的', '大小'], a=1)
d1 = [('🍎 蘋果', 6), ('🍌 香蕉', 3), ('🍇 葡萄', 8), ('🍊 橘子', 5)]
tb = '水果|' + '|'.join(k for k, _ in d1) + ';人數|' + '|'.join(str(v) for _, v in d1)
choice_q(u, f'一年一班喜歡的水果：{{{{tbl:{tb}}}}}最多人喜歡哪一種水果？', '🍇 葡萄', ['🍎 蘋果', '🍌 香蕉'])
add(u, type='fill', q=f'一年一班喜歡的水果：{{{{tbl:{tb}}}}}喜歡蘋果的比喜歡香蕉的多 {{}} 人。', a=[3])
add(u, type='fill', q=f'一年一班喜歡的水果：{{{{tbl:{tb}}}}}喜歡香蕉和橘子的一共有 {{}} 人。', a=[8])
choice_q(u, f'一年一班喜歡的水果：{{{{tbl:{tb}}}}}最少人喜歡哪一種水果？', '🍌 香蕉', ['🍊 橘子', '🍎 蘋果'])
d2 = [('🐶', 4), ('🐱', 7), ('🐰', 2), ('🐢', 5)]
pg = ','.join(f'{k}={v}' for k, v in d2)
add(u, type='fill', q=f'小朋友家裡養的動物（一個 ● 代表 1 家）：{{{{pgraph:{pg}}}}}養 🐱 的有 {{}} 家，養 🐰 的有 {{}} 家。', a=[7, 2])
choice_q(u, f'小朋友家裡養的動物（一個 ● 代表 1 家）：{{{{pgraph:{pg}}}}}養哪一種動物的最多？', '🐱', ['🐶', '🐢'])
add(u, type='fill', q=f'小朋友家裡養的動物（一個 ● 代表 1 家）：{{{{pgraph:{pg}}}}}養 🐶 的比養 🐰 的多 {{}} 家。', a=[2])
d3 = [('晴天 ☀️', 9), ('陰天 ☁️', 6), ('雨天 🌧️', 4)]
tb3 = '天氣|' + '|'.join(k for k, _ in d3) + ';天數|' + '|'.join(str(v) for _, v in d3)
add(u, type='fill', q=f'〈主角〉記錄了 19 天的天氣：{{{{tbl:{tb3}}}}}晴天比雨天多 {{}} 天。', a=[5])
add(u, type='tf', q=f'〈主角〉記錄了 19 天的天氣：{{{{tbl:{tb3}}}}}陰天的天數最多。', a=False)
add(u, type='fill', q='{{pgraph:🚗=6,🚌=3,🚲=8}}一個 ● 代表 1 輛，🚲 有 {} 輛，一共有 {} 輛車。', a=[8, 17])

# =====================================================================
# 10 加減總複習（判斷加減、列算式、連續情境）
# =====================================================================
u = unit('u10', '加減總複習', '判斷用加法還是減法、列算式、連續情境')
mixed = [(t, '+') for t in ADD_T] + [(t, '-') for t in SUB_T]
rng.shuffle(mixed)
# 人數、動物這類不適合用很大的數，只有錢、頁數、卡片、彈珠等才出二位數
BIG_OK = ('元', '頁', '張', '顆', '枝')
gen_for = lambda t: g_mix if t[1] in BIG_OK else rng.choice([g_carry, g_20])
for t, op in mixed[:8]: story_judge(u, t, op, gen_for(t))
for t, op in mixed[8:22]: story_write(u, t, op, gen_for(t))
for t, op in mixed[22:24]: story_pick(u, t, op, gen_for(t))
for a, b, op in [(12, 5, '-'), (8, 7, '+'), (40, 30, '+'), (66, 6, '-')]:
    v = a + b if op == '+' else a - b
    add(u, type='choice', q=f'{a} ○ {b} = {v}，○ 裡要填什麼？', opts=['+', '-'], a=0 if op == '+' else 1, big=True)
for a, b, op in [(15, 6, '-'), (9, 8, '+')]:
    right = f'有 {a} 顆糖，吃掉 {b} 顆' if op == '-' else f'有 {a} 顆糖，又買了 {b} 顆'
    wrong = f'有 {a} 顆糖，又買了 {b} 顆' if op == '-' else f'有 {a} 顆糖，吃掉 {b} 顆'
    v = a + b if op == '+' else a - b
    choice_q(u, f'哪一個故事可以用 {a} {op} {b} = {v} 來算？', right, [wrong])
for ops in ['+-', '-+', '++', '--']:
    chain(u, CHAIN_T[ops][0], ops, g3_20)
chain(u, CHAIN_T['+-'][1], '+-', g3_tens)
chain(u, CHAIN_T['-+'][1], '-+', g3_20)
for x, y in [((8, '+', 5), 12), ((15, '-', 7), 8), ((30, '+', 40), 80)]:
    v = x[0] + x[2] if x[1] == '+' else x[0] - x[2]
    cmp_q(u, f'比大小：{x[0]} {x[1]} {x[2]} ○ {y}', v, y)

# ---------- 連連看、畫圖題、是非題補充與題型比例（2026-12-04 新增；獨立亂數，舊題目與題號不變）----------
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import qtypes as QT
r4 = random.Random(20261206)
MK = QT.Maker(add, r4, PEOPLE)
U = {x['id']: x for x in units}
def tf(u, q, a):
    add(u, type='tf', q=q, a=a)
def g15(op):   # 畫○用：11～15 以內，進位/退位
    while True:
        a, b = r4.randint(3, 9), r4.randint(2, 9)
        if 10 < a + b <= 15: return (a, b) if op == '+' else (a + b, b)

u = U['u1']; u['mix'] = QT.MIX_NUM
match_q(u, '連連看：十和一', ['7 個十和 3 個一', '3 個十和 7 個一', '9 個十', '10 個十'], [73, 37, 90, 100])
match_q(u, '連連看：國字和數字', ['八十五', '五十八', '六十'], [85, 58, 60])
match_q(u, '連連看：算一算是多少？', ['比 49 多 1', '比 70 少 1', '比 99 多 1'], [50, 69, 100])
for lo, hi in [(31, 39), (41, 49), (23, 45), (31, 48)]:
    MK.ring(u, lo, hi)
tf(u, '56 的十位是 5。', True)
tf(u, '89 比 98 大。', False)
tf(u, '100 是 10 個十。', True)

u = U['u2']; u['mix'] = QT.MIX_MEASURE
match_q(u, '連連看：紙條有幾格長？', ['{{gridbar:4:#f28b82:9}}', '{{gridbar:6:#81c995:9}}', '{{gridbar:9:#8ab4f8:9}}'], ['4 格', '6 格', '9 格'])
match_q(u, '連連看：長度算一算', ['3 格 + 4 格', '9 格 - 5 格', '6 格 + 6 格'], ['7 格', '4 格', '12 格'])
match_q(u, '連連看：用迴紋針量，有幾個長？', ['{{measure:6}}', '{{measure:4}}', '{{measure:7}}'], ['6 個', '4 個', '7 個'])
tf(u, '用不一樣長的東西量，量出來的數字不能直接比。', True)

u = U['u3']; u['mix'] = QT.MIX_CALC
match_q(u, '連連看：算式和答案', ['8 + 5', '9 + 9', '7 + 7', '6 + 5'], [13, 18, 14, 11])
match_q(u, '連連看：湊十，答案一樣的配一對', ['9 + 4', '8 + 6', '7 + 5'], ['10 + 3', '10 + 4', '10 + 2'])
match_q(u, '連連看：圖和算式配一配', ['{{tenframe:9:3}}', '{{tenframe:8:5}}', '{{tenframe:7:4}}'], ['9 + 3', '8 + 5', '7 + 4'])
for t in [QT.DRAW_ADD[0], QT.DRAW_ADD[3], QT.DRAW_ADD[5]]: MK.draw_add(u, t, g15)
tf(u, '8 + 7 = 15', True)
tf(u, '9 + 6 = 14', False)
tf(u, '9 + 5 可以想成 10 + 4。', True)

u = U['u4']; u['mix'] = QT.MIX_CONCEPT
match_q(u, '連連看：有幾個積木？', ['{{cubes:2,1}}', '{{cubes:3,2,1}}', '{{cubes:2,2}}'], ['3 個', '6 個', '4 個'])
match_q(u, '連連看：有幾個角？', ['{{shape:triangle}}', '{{shape:rect}}', '{{shape:circle}}'], ['3 個角', '4 個角', '沒有角'])
match_q(u, '連連看：會不會滾？', ['{{solid:ball}}', '{{solid:cyl}}', '{{solid:cube}}'], ['怎麼放都會滾', '躺下來會滾', '不會滾'])

u = U['u5']; u['mix'] = QT.MIX_CALC
match_q(u, '連連看：算式和答案', ['13 - 5', '18 - 9', '14 - 7', '12 - 9'], [8, 9, 7, 3])
match_q(u, '連連看：同一家的加法和減法', ['8 + 6 = 14', '9 + 7 = 16', '5 + 7 = 12'], ['14 - 6 = 8', '16 - 7 = 9', '12 - 7 = 5'])
match_q(u, '連連看：答案一樣的配一對', ['11 - 3', '15 - 6', '12 - 7'], ['10 - 2', '13 - 4', '9 - 4'])
for t in [QT.DRAW_SUB[0], QT.DRAW_SUB[1], QT.DRAW_SUB[3]]: MK.draw_sub(u, t, g15)
tf(u, '15 - 8 = 7', True)
tf(u, '12 - 5 = 6', False)
tf(u, '13 - 4 = 9，所以 9 + 4 = 13。', True)

u = U['u6']; u['mix'] = {'match': 1, 'tf': 1, 'choice': 2, 'fill': 3, 'write': 3}
match_q(u, '連連看：算式和答案', ['30 + 20', '45 + 4', '68 - 5', '90 - 60'], [50, 49, 63, 30])
match_q(u, '連連看：算式和答案', ['26 + 3', '57 - 7', '40 + 8', '79 - 4'], [29, 50, 48, 75])
match_q(u, '連連看：整十算一算', ['3 個十 + 4 個十', '8 個十 - 5 個十', '2 個十 + 6 個十'], [70, 30, 80])
tf(u, '40 + 30 = 70', True)
tf(u, '56 - 6 = 49', False)
tf(u, '25 + 4 = 29', True)

u = U['u7']; u['mix'] = QT.MIX_MEASURE
match_q(u, '連連看：一共有幾元？', ['{{coins:10,10,5}}', '{{coins:50,1,1}}', '{{coins:10,5,1}}', '{{coins:100}}'], ['25 元', '52 元', '16 元', '100 元'])
match_q(u, '連連看：一樣多的錢配一對', ['{{coins:10}}', '{{coins:50}}', '{{coins:5}}'], ['{{coins:5,5}}', '{{coins:10,10,10,10,10}}', '{{coins:1,1,1,1,1}}'])
match_q(u, '連連看：一共有幾元？', ['{{coins:50,10}}', '{{coins:10,10,1,1}}', '{{coins:5,5,5}}'], ['60 元', '22 元', '15 元'])
tf(u, '2 個 5 元和 1 個 10 元一樣多。', True)

u = U['u8']; u['mix'] = QT.MIX_CONCEPT
match_q(u, '連連看：時鐘和時間', ['{{clock:3:30}}', '{{clock:12:0}}', '{{clock:9:30}}'], ['3 點半', '12 點', '9 點半'])
match_q(u, '連連看：星期幾？', ['今天星期一，明天是', '今天星期五，昨天是', '今天星期六，明天是'], ['星期二', '星期四', '星期日'])
match_q(u, '連連看：什麼時候做這件事？', ['🍳 吃早餐', '🌙 看星星', '🍱 吃午餐'], ['早上', '晚上', '中午'])
tf(u, '一個星期有 7 天。', True)

u = U['u9']; u['mix'] = QT.MIX_CONCEPT
match_q(u, '連連看：分一分，是哪一類？', ['🍎', '🐶', '🚗', '🌷'], ['水果', '動物', '車子', '花'])
match_q(u, '連連看：看統計圖{{pgraph:🍎=5,🍌=3,🍇=6}}', ['🍎', '🍌', '🍇'], ['5 個', '3 個', '6 個'])
match_q(u, '連連看：牠們住在哪裡？', ['🐟', '🐦', '🐶'], ['在水裡游', '在天上飛', '在地上跑'])
tf(u, '看統計圖{{pgraph:🍎=5,🍌=3,🍇=6}}🍇 最多。', True)
tf(u, '看統計圖{{pgraph:🍎=5,🍌=3,🍇=6}}🍎 比 🍌 少。', False)
tf(u, '🐱、🐶、🐰 都是動物。', True)

u = U['u10']; u['mix'] = QT.MIX_CALC
match_q(u, '連連看：算式和答案', ['9 + 7', '15 - 8', '40 + 30', '56 - 6'], [16, 7, 70, 50])
match_q(u, '連連看：故事和算式配一配', ['有 12 顆糖，吃掉 5 顆', '有 8 隻鳥，又飛來 6 隻', '哥哥 15 張，弟弟 9 張，哥哥多幾張？'], ['12 - 5', '8 + 6', '15 - 9'])
match_q(u, '連連看：答案一樣的配一對', ['7 + 8', '18 - 9', '6 + 6'], ['9 + 6', '14 - 5', '20 - 8'])
MK.draw_add(u, QT.DRAW_ADD[2], g15)
MK.draw_sub(u, QT.DRAW_SUB[2], g15)
tf(u, '有 14 個人，下車 6 個人，要用減法算。', True)
tf(u, '9 + 9 = 19', False)
tf(u, '50 + 20 = 70', True)
QT.check(units)

# 檢查：答案都要是整數、不能是負數
for uu in units:
    for q in uu['questions']:
        for v in ([q] + q.get('variants', [])):
            if q['type'] in ('fill',) and 'a' in v:
                assert all(isinstance(x, int) and x >= 0 for x in v['a']), q
            if q['type'] == 'write':
                assert isinstance(v['a'], int) and v['a'] >= 0, q

data = {'title': '一年級下學期', 'units': units}
out = os.path.join(os.path.dirname(__file__), '..', 'data', 'g1b.js')
with open(out, 'w', encoding='utf-8') as f:
    f.write('/* 一年級下學期題庫：由 tools/make_g1b.py 產生，請改那個檔案再重新產生。\n')
    f.write('   題型 type：tf 是非、choice 選擇、fill 填空（{} 是要填的格子）、match 連連看、order 排順序、write 手寫算式\n')
    f.write('   圖示：{{coins:50,10}} {{tenframe:9:4}} {{cubes:3,2}} {{solid:cyl}} {{fig:house}} {{gridbar:5:顏色:10}} {{nline:30:50:5:A=38}}\n')
    f.write('         {{split:8:3:□}} {{packs:🍬:3:4}} {{items:🍎,🍌}} {{cal:2027:3:10}} {{tbl:a|b;c|d}} {{pgraph:🍎=5}} {{hgrid:41:3:45=A}} {{shelf:🍎,🍌;🐶}} */\n')
    f.write('window.QBANK = window.QBANK || {};\nwindow.QBANK["1b"] = ')
    f.write(json.dumps(data, ensure_ascii=False, indent=1))
    f.write(';\n')
for uu in units: print(uu['id'], uu['title'], len(uu['questions']))
print(sum(len(u['questions']) for u in units), 'questions')
