# 一上、一下共用的「畫圖題」產生工具（2026-12-04 新增）
#   draw：先畫○再列式。draw={'n': 要畫幾個○, 'x': 要劃掉幾個}；有 op 就要寫算式，有 a 就要填答案
#   ring：十個一圈。ring={'e': 圖案, 'n': 一共幾個}；ask 是圈完後要填的句子（{} 是填空格），a 是答案
# 題型比例 MIX：每 10 題各題型大約出幾題（js/app.js 抽題時照這個比例，題目不夠會自動用其他題型補）
#   match 連連看、draw 畫圖題（draw/ring）、tf 是非、choice 選擇（含排順序）、fill 填空、write 手寫算式

MIX_CALC = {'match': 1, 'draw': 1, 'tf': 1, 'choice': 2, 'fill': 2, 'write': 3}   # 加減計算
MIX_NUM = {'match': 1, 'draw': 1, 'tf': 2, 'choice': 2, 'fill': 4}                # 認識數
MIX_CONCEPT = {'match': 1, 'tf': 2, 'choice': 4, 'fill': 3}                       # 形狀、時鐘、長度、位置、統計
MIX_MEASURE = {'match': 1, 'tf': 2, 'choice': 3, 'fill': 3, 'write': 1}           # 長度加減、錢幣（有應用題）

NV = 6

# 能數的東西：(圖案, 量詞, 名稱)
THINGS = [('🌷', '朵', '花'), ('🍎', '顆', '蘋果'), ('⭐', '顆', '星星'), ('🐟', '條', '魚'),
          ('🍬', '顆', '糖果'), ('🐥', '隻', '小雞'), ('🎈', '個', '氣球'), ('🍓', '顆', '草莓')]

# 加法：(題目, 量詞, 名稱)
DRAW_ADD = [
    ('花瓶裡有 {a} 朵紅花和 {b} 朵黃花，一共有幾朵花？', '朵', '花'),
    ('籃子裡有 {a} 顆橘子，{n}又放進去 {b} 顆，現在籃子裡有幾顆？', '顆', '橘子'),
    ('公園裡有 {a} 隻小狗在玩，又跑來 {b} 隻，現在有幾隻小狗？', '隻', '小狗'),
    ('魚缸裡有 {a} 條金魚，{n}又買了 {b} 條放進去，現在魚缸裡有幾條金魚？', '條', '金魚'),
    ('樹上有 {a} 顆蘋果，地上有 {b} 顆蘋果，一共有幾顆蘋果？', '顆', '蘋果'),
    ('{n}有 {a} 張貼紙，{m}又送給{n} {b} 張，{n}現在有幾張貼紙？', '張', '貼紙'),
]
# 減法：(題目, 量詞, 名稱, 劃掉的是什麼)
DRAW_SUB = [
    ('盤子裡有 {a} 塊餅乾，{n}吃掉 {b} 塊，盤子裡還剩幾塊？', '塊', '餅乾', '吃掉的'),
    ('電線上有 {a} 隻小鳥，飛走了 {b} 隻，還剩幾隻？', '隻', '小鳥', '飛走的'),
    ('{n}有 {a} 枝鉛筆，送給{m} {b} 枝，{n}還剩幾枝？', '枝', '鉛筆', '送走的'),
    ('冰箱裡有 {a} 瓶牛奶，喝掉了 {b} 瓶，還剩幾瓶？', '瓶', '牛奶', '喝掉的'),
    ('{n}有 {a} 個氣球，破了 {b} 個，還剩幾個？', '個', '氣球', '破掉的'),
]


class Maker:
    def __init__(self, add, rng, people):
        self.add, self.rng, self.people = add, rng, people

    def variants(self, u, build, **fixed):
        vs, seen = [], set()
        while len(vs) < NV:
            v = build()
            key = v['q'] + str(v.get('ring', ''))
            if key in seen: continue
            seen.add(key); vs.append(v)
        self.add(u, **fixed, **vs[0], variants=vs)

    def names(self, s):
        n, m = self.rng.sample(self.people, 2)
        return s.replace('{n}', n).replace('{m}', m)

    # 只畫○：畫出 n 個
    def draw_count(self, lo, hi):
        def build():
            n = self.rng.randint(lo, hi)
            return {'q': f'在下面畫出 {n} 個 ○。', 'draw': {'n': n, 'x': 0}}
        return build

    # 畫○，答案是畫了幾個（比 k 多 d）
    def draw_more(self, lo, hi):
        def build():
            k = self.rng.randint(lo, hi); d = self.rng.randint(1, 3)
            return {'q': f'先畫 {k} 個 ○，再多畫 {d} 個 ○。\n一共畫了幾個 ○？', 'draw': {'n': k + d, 'x': 0}, 'a': k + d}
        return build

    def draw_add(self, u, tpl, gen):
        text, un, noun = tpl
        def build():
            a, b = gen('+')
            q = self.names(text.replace('{a}', str(a)).replace('{b}', str(b)))
            return {'q': q + f'\n先畫 ○（一{un}{noun}畫一個 ○），再寫算式和答案。', 'draw': {'n': a + b, 'x': 0}, 'a': a + b}
        self.variants(u, build, type='draw', op='+', unit=un, tag='先畫○再列式')

    def draw_sub(self, u, tpl, gen):
        text, un, noun, gone = tpl
        def build():
            a, b = gen('-')
            q = self.names(text.replace('{a}', str(a)).replace('{b}', str(b)))
            return {'q': q + f'\n先畫 ○（一{un}{noun}畫一個 ○），再用 ／ 把{gone}劃掉，最後寫算式和答案。', 'draw': {'n': a, 'x': b}, 'a': a - b}
        self.variants(u, build, type='draw', op='-', unit=un, tag='先畫○再列式')

    def ring(self, u, lo, hi, things=None):
        things = things or THINGS
        def build():
            e, un, noun = self.rng.choice(things)
            n = self.rng.randint(lo, hi)
            while n % 10 == 0: n = self.rng.randint(lo, hi)
            return {'q': f'一共有幾{un}{noun}？\n先把 10 {un}{noun}圈成一圈，再數數看。', 'ring': {'e': e, 'n': n},
                    'ask': f'有 {{}} 個十和 {{}} 個一，一共有 {{}} {un}{noun}。', 'a': [n // 10, n % 10, n]}
        self.variants(u, build, type='ring', tag='十個一圈')


def check(units):
    for u in units:
        assert u.get('mix'), u['id']
        for q in u['questions']:
            for v in [q] + q.get('variants', []):
                if q['type'] == 'draw':
                    d = v['draw']; assert 1 <= d['n'] <= 20 and 0 <= d['x'] < d['n'], q['id']
                    if 'a' in v: assert v['a'] == d['n'] - d['x'], q['id']
                if q['type'] == 'ring':
                    r = v['ring']; assert v['a'] == [r['n'] // 10, r['n'] % 10, r['n']] and r['n'] <= 50, q['id']
                if q['type'] == 'match':
                    assert len(q['left']) == len(q['right']) == len(set(q['right'])) == len(q['a']), q['id']
