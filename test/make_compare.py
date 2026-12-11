# Compares two months with and without Dossier for the six personas. Writes formulas; sensitivity is computed with the same rules in Python.
import json, sys
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.comments import Comment
from openpyxl.utils import get_column_letter as L
import datetime as dt

R = json.load(open('results.json', encoding='utf-8')); B = json.load(open('behavior.json', encoding='utf-8')); OUT = sys.argv[1]
F = 'Arial'; f_in = Font(name=F, color='0000FF'); f_eng = Font(name=F, color='7030A0'); f_link = Font(name=F, color='008000'); f_n = Font(name=F)
f_h = Font(name=F, bold=True, color='FFFFFF'); f_b = Font(name=F, bold=True); f_t = Font(name=F, bold=True, size=14)
fill_h = PatternFill('solid', fgColor='3B2F7A'); fill_key = PatternFill('solid', fgColor='FFFF00'); fill_a = PatternFill('solid', fgColor='F2F2F2'); fill_b = PatternFill('solid', fgColor='EDE9FC'); fill_good = PatternFill('solid', fgColor='E2F5D8')
thin = Side(style='thin', color='D0CCE8'); box = Border(left=thin, right=thin, top=thin, bottom=thin)
VND = '#,##0 "đ";[Red]-#,##0 "đ";-'; PCT = '0%;[Red]-0%;-'
def d(m): return dt.date(int(m[:4]), int(m[5:]), 1)
def put(ws, r, c, v, font=f_n, fmt=None, wrap=False, fill=None):
    x = ws.cell(r, c, v); x.font = font; x.border = box
    if fmt: x.number_format = fmt
    if wrap: x.alignment = Alignment(wrap_text=True, vertical='top')
    if fill: x.fill = fill
    return x
def head(ws, row, cols, widths=None, fills=None):
    for i, c in enumerate(cols, 1):
        x = ws.cell(row, i, c); x.font = f_h; x.fill = fill_h; x.alignment = Alignment(wrap_text=True, vertical='center'); x.border = box
    ws.row_dimensions[row].height = 44
    if widths:
        for i, w in enumerate(widths, 1): ws.column_dimensions[L(i)].width = w
def title(ws, t, sub): ws['A1'] = t; ws['A1'].font = f_t; ws['A2'] = sub; ws['A2'].font = Font(name=F, italic=True, color='555555')

PARAMS = [('r', 'Mức kéo chi linh hoạt về đúng kế hoạch nhờ Dossier', 0.4,
           'Giả định chính. 0% = Dossier không đổi hành vi chi; 100% = người dùng chi đúng ngân sách Dossier. Cơ chế: kiểm tra lúc thanh toán khi vượt mức hôm nay, hạn mức mỗi ngày, nhắc khi lệch. Vòng test 1 chỉ có điểm đánh giá (2/3 người thấy kiểm tra thanh toán hữu ích), chưa đo chi tiêu thật, nên dùng mức trung bình 40% và xem bảng độ nhạy.'),
          ('mpc', 'Phần tiền thưởng (tiền bất ngờ) bị tiêu nếu không có Dossier', 0.5,
           'Tham chiếu: Jappelli & Pistaferri (2014, AEJ: Macroeconomics), xu hướng tiêu dùng biên trung bình khoảng 48% với thu nhập bất ngờ. Sinh viên có thể cao hơn.'),
          ('boost', 'Phần tiền thưởng người dùng gửi vào gói tăng tốc khi Dossier gợi ý', 0.5,
           'Giả định. Dossier gợi ý ngay lúc tiền vào, trước khi người dùng kịp tiêu. Phần không gửi vẫn bị tiêu theo tỷ lệ ở dòng trên.'),
          ('manual', 'Phần tiền dư cuối tháng người dùng tự chuyển vào tiết kiệm (không có Dossier)', 0.2,
           'Giả định: người dùng có ý định để dành nhưng hay quên. Tham chiếu: Karlan, McConnell, Mullainathan & Zinman (2016, Management Science), chỉ riêng tin nhắc nhở đã tăng số dư tiết kiệm khoảng 6%, cho thấy khoảng cách lớn giữa ý định và hành động.')]

wb = Workbook()
# ---------------- Giả định ----------------
ga = wb.active; ga.title = 'Giả định'
title(ga, 'Test: Dossier có thực sự giúp tiết kiệm không?', 'So sánh cùng một người dùng trong 2 tháng (12/2026 và 01/2027): A không dùng Dossier, B dùng Dossier.')
ga['A4'] = 'Cách đọc màu: chữ xanh dương là số đầu vào sửa được; chữ đen là công thức; chữ tím là kết quả engine Dossier trong demo; nền vàng là giả định chính.'; ga['A4'].font = Font(name=F, italic=True)
head(ga, 6, ['Tham số', 'Giá trị', 'Nguồn và lý do'], [58, 12, 110]); P = {}
for i, (k, name, v, note) in enumerate(PARAMS):
    r = 7 + i; put(ga, r, 1, name, wrap=True); c = put(ga, r, 2, v, f_in, '0%'); c.fill = fill_key; put(ga, r, 3, note, wrap=True); ga.row_dimensions[r].height = 58; P[k] = f"'Giả định'!$B${r}"
r = 12; ga.cell(r, 1, 'Cách mô phỏng').font = f_b; r += 1
for t in ['Cùng thu nhập, khoản cố định, tiền ăn (theo kế hoạch Dossier: người thuê trọ ít nhất 40.000 đ/ngày, vì ăn là chi thật dù có Dossier hay không), học tập, đi lại, sự kiện, tiền thưởng và chi bất ngờ ở cả A và B. Chỉ khác cách xử lý tiền dư và mức chi linh hoạt.',
          'Chi linh hoạt khi không có Dossier = ngân sách linh hoạt người dùng tự khai × (1 + mức hay chi lố của người đó, sheet Input).',
          'Chi linh hoạt khi có Dossier = chi khi không có Dossier − r × (chi khi không có Dossier − ngân sách linh hoạt của kế hoạch Dossier). r là tham số chính ở trên.',
          'B: khi tiền vào tài khoản, Dossier đề xuất gửi đúng phần để dành của kế hoạch (engine trong demo). Người dùng đồng ý hoặc để sau như ở test trước. Tiền thưởng giữa tháng được gợi ý gói tăng tốc.',
          'B: nếu tài khoản thanh toán thiếu tiền cuối tháng (chi lố, chi bất ngờ), người dùng rút lại từ tiết kiệm, Quỹ bất ngờ trước. A: thiếu tiền thì ghi âm (vay bạn bè, gia đình).',
          'A: cuối tháng người dùng tự chuyển một phần tiền dư vào tiết kiệm (tham số "manual").',
          'Tiết kiệm ròng = tổng tiền vào − tổng chi tiêu. Đây là số đo chính: tiền chuyển qua lại giữa các tài khoản không được tính là tiết kiệm thêm.',
          'Không tính lãi (2 tháng, lãi rất nhỏ so với chênh lệch chi tiêu). Số dư tài khoản thanh toán đầu tháng 12 coi như 0 ở cả hai kịch bản.']:
    c = ga.cell(r, 1, '• ' + t); c.font = f_n; c.alignment = Alignment(wrap_text=True, vertical='top'); ga.merge_cells(start_row=r, start_column=1, end_row=r, end_column=3); ga.row_dimensions[r].height = 30; r += 1

# ---------------- Input ----------------
ip = wb.create_sheet('Input')
title(ip, 'Input mỗi người dùng mỗi tháng', 'Thu nhập, ngân sách tự khai (giống test trước) và giả định hành vi.')
cols = ['Mã', 'Người dùng', 'Tháng', 'Tiền về chính', 'Tiền thưởng giữa tháng', 'Nguồn tiền thưởng', 'Chi bất ngờ', 'Lý do chi bất ngờ', 'Khoản cố định', 'Thiết yếu + học tập + giao thông + sự kiện',
        'Ngân sách linh hoạt tự khai', 'Ngân sách linh hoạt theo kế hoạch Dossier', 'Mức hay chi lố linh hoạt (không có Dossier)', 'Vì sao', 'Phần để dành Dossier đề xuất', 'Trong đó vào Quỹ bất ngờ', 'Quyết định khi Dossier đề xuất']
head(ip, 4, cols, [6, 28, 10, 13, 13, 18, 12, 16, 13, 16, 14, 15, 13, 30, 14, 13, 14])
IN = {}; r = 5; ROWS = []
for p in R['personas']:
    b = B[p['key']]
    for k, m in enumerate(p['months']):
        a = m['ans']; fixed = sum(a['fixed'].values()); ess = m['budgets']['thiet_yeu'] + a['cats']['hoc_tap'] + a['cats']['giao_thong'] + a.get('eventAmt', 0)
        flexU = a['cats']['giai_tri'] + a['cats']['mua_sam'] + a['cats']['an_vat']
        v = [p['key'], p['name'], d(m['month']), a['income'], b['windfall'][k], b['windfallWhy'][k] or '-', b['shock'][k], b['shockWhy'][k] or '-', fixed, ess, flexU, m['flexBudget'], b['over'], b['why'], m['surplus'], m['toBuffer'], 'Đồng ý' if m['decision'] == 'accept' else 'Để sau']
        fonts = [f_n, f_n, f_n] + [f_in] * 9 + [f_in, f_in, f_eng, f_eng, f_in]; fonts[11] = f_eng
        fmts = [None, None, 'mm/yyyy', VND, VND, None, VND, None, VND, VND, VND, VND, '0%', None, VND, VND, None]
        for i, x in enumerate(v, 1): put(ip, r, i, x, fonts[i - 1], fmts[i - 1])
        IN[(p['key'], k)] = r; ROWS.append((p, k, dict(zip(['key', 'name', 'month', 'inc', 'wind', 'wwhy', 'shock', 'swhy', 'fixed', 'ess', 'flexU', 'flexP', 'over', 'why', 'sweep', 'tobuf', 'dec'], v)))); r += 1
ip.freeze_panes = 'C5'

# ---------------- Mô phỏng ----------------
ms = wb.create_sheet('Mô phỏng A và B')
title(ms, 'Mô phỏng từng tháng: A không có Dossier, B có Dossier', 'Mọi ô là công thức, tự tính lại khi sửa Input hoặc Giả định.')
mc = ['Mã', 'Tháng', 'Tổng tiền vào',
      'A: chi linh hoạt', 'A: tổng chi', 'A: TK thanh toán đầu tháng', 'A: còn lại trước khi tự gửi', 'A: tự gửi tiết kiệm cuối tháng', 'A: TK thanh toán cuối tháng', 'A: tiền trong tiết kiệm (cộng dồn)',
      'B: chi linh hoạt', 'B: tổng chi', 'B: gửi theo kế hoạch', 'B: gửi tăng tốc từ tiền thưởng', 'B: TK thanh toán đầu tháng', 'B: TK trước khi rút lại', 'B: rút lại từ tiết kiệm', 'B: TK thanh toán cuối tháng', 'B: tiền trong tiết kiệm (cộng dồn)', 'B: Quỹ bất ngờ (cộng dồn)']
head(ms, 4, mc, [6, 10, 14] + [14] * 7 + [14] * 10)
for c in range(4, 11): ms.cell(4, c).fill = PatternFill('solid', fgColor='595959')
MS = {}; r = 5
for p, k, _ in ROWS:
    i = IN[(p['key'], k)]; I = lambda col: f"Input!{col}{i}"; prev = MS.get((p['key'], k - 1))
    put(ms, r, 1, f"=Input!A{i}", f_link); put(ms, r, 2, f"=Input!C{i}", f_link, 'mm/yyyy')
    put(ms, r, 3, f"={I('D')}+{I('E')}", fmt=VND)
    # A
    put(ms, r, 4, f"=ROUND({I('K')}*(1+{I('M')}),-3)", fmt=VND, fill=fill_a)
    put(ms, r, 5, f"={I('I')}+{I('J')}+D{r}+ROUND({I('E')}*{P['mpc']},-3)+{I('G')}", fmt=VND, fill=fill_a)
    put(ms, r, 6, f"=I{prev}" if prev else 0, fmt=VND, fill=fill_a)
    put(ms, r, 7, f"=F{r}+C{r}-E{r}", fmt=VND, fill=fill_a)
    put(ms, r, 8, f"=FLOOR(MAX(0,G{r})*{P['manual']},10000)", fmt=VND, fill=fill_a)
    put(ms, r, 9, f"=G{r}-H{r}", fmt=VND, fill=fill_a)
    put(ms, r, 10, f"=H{r}" + (f"+J{prev}" if prev else ''), fmt=VND, fill=fill_a)
    # B
    put(ms, r, 11, f"=ROUND(D{r}-{P['r']}*MAX(0,D{r}-{I('L')}),-3)", fmt=VND, fill=fill_b)
    put(ms, r, 12, f"={I('I')}+{I('J')}+K{r}+ROUND({I('E')}*(1-{P['boost']})*{P['mpc']},-3)+{I('G')}", fmt=VND, fill=fill_b)
    put(ms, r, 13, f"=IF({I('Q')}=\"Đồng ý\",{I('O')},0)", fmt=VND, fill=fill_b)
    put(ms, r, 14, f"=FLOOR({I('E')}*{P['boost']},10000)", fmt=VND, fill=fill_b)
    put(ms, r, 15, f"=R{prev}" if prev else 0, fmt=VND, fill=fill_b)
    put(ms, r, 16, f"=O{r}+C{r}-L{r}-M{r}-N{r}", fmt=VND, fill=fill_b)
    put(ms, r, 17, f"=MIN(MAX(0,-P{r})," + (f"S{prev}" if prev else '0') + f"+M{r}+N{r})", fmt=VND, fill=fill_b)
    put(ms, r, 18, f"=P{r}+Q{r}", fmt=VND, fill=fill_b)
    put(ms, r, 19, (f"S{prev}+" if prev else '=') .replace('S', '=S', 1) + f"M{r}+N{r}-Q{r}" if prev else f"=M{r}+N{r}-Q{r}", fmt=VND, fill=fill_b)
    put(ms, r, 20, f"=MAX(0," + (f"T{prev}+" if prev else '') + f"IF({I('Q')}=\"Đồng ý\",{I('P')},0)-Q{r})", fmt=VND, fill=fill_b)
    MS[(p['key'], k)] = r; r += 1
ms.freeze_panes = 'C5'

# ---------------- Tổng hợp ----------------
th = wb.create_sheet('Tổng hợp', 0)
title(th, 'Kết quả sau 2 tháng: có Dossier so với không có Dossier', 'Giả định chính: Dossier kéo chi linh hoạt về kế hoạch 40% (sửa ở sheet Giả định). Xem sheet Độ nhạy trước khi kết luận.')
tc = ['Mã', 'Người dùng', 'Tổng tiền vào 2 tháng', 'A: tổng chi', 'B: tổng chi', 'A: tiết kiệm ròng', 'B: tiết kiệm ròng', 'Dossier giúp tiết kiệm thêm', 'Tỷ lệ tiết kiệm A', 'Tỷ lệ tiết kiệm B',
      'A: tiền đã vào tiết kiệm', 'B: tiền đã vào tiết kiệm', 'B: số tiền phải rút lại', 'B: TK thanh toán cuối kỳ', 'A: TK thanh toán cuối kỳ', 'Nhận xét']
head(th, 4, tc, [6, 28, 14, 14, 14, 14, 14, 15, 10, 10, 14, 14, 13, 14, 14, 66])
r = 5; TH = {}
for p in R['personas']:
    a, b = MS[(p['key'], 0)], MS[(p['key'], 1)]
    put(th, r, 1, p['key']); put(th, r, 2, p['name'])
    put(th, r, 3, f"='Mô phỏng A và B'!C{a}+'Mô phỏng A và B'!C{b}", f_link, VND)
    put(th, r, 4, f"='Mô phỏng A và B'!E{a}+'Mô phỏng A và B'!E{b}", f_link, VND)
    put(th, r, 5, f"='Mô phỏng A và B'!L{a}+'Mô phỏng A và B'!L{b}", f_link, VND)
    put(th, r, 6, f"=C{r}-D{r}", fmt=VND); put(th, r, 7, f"=C{r}-E{r}", fmt=VND)
    put(th, r, 8, f"=G{r}-F{r}", f_b, VND, fill=fill_good)
    put(th, r, 9, f"=IF(C{r}=0,0,F{r}/C{r})", fmt=PCT); put(th, r, 10, f"=IF(C{r}=0,0,G{r}/C{r})", fmt=PCT)
    put(th, r, 11, f"='Mô phỏng A và B'!J{b}", f_link, VND); put(th, r, 12, f"='Mô phỏng A và B'!S{b}", f_link, VND)
    put(th, r, 13, f"='Mô phỏng A và B'!Q{a}+'Mô phỏng A và B'!Q{b}", f_link, VND)
    put(th, r, 14, f"='Mô phỏng A và B'!R{b}", f_link, VND); put(th, r, 15, f"='Mô phỏng A và B'!I{b}", f_link, VND)
    TH[p['key']] = r; r += 1
TOT = r
put(th, r, 2, 'Cả 6 người dùng', f_b)
for c in (3, 4, 5, 6, 7, 8, 11, 12, 13, 14, 15): put(th, r, c, f"=SUM({L(c)}5:{L(c)}{r-1})", f_b, VND)
put(th, r, 9, f"=IF(C{r}=0,0,F{r}/C{r})", f_b, PCT); put(th, r, 10, f"=IF(C{r}=0,0,G{r}/C{r})", f_b, PCT)
th.freeze_panes = 'C5'

# ---------------- Python mirror for sensitivity ----------------
def sim(rr, mpc=0.5, boost=0.5, manual=0.2):
    out = {}
    for p in R['personas']:
        Aacc = Asav = Bacc = Bsav = 0; inc = Asp = Bsp = wd = 0
        for pp, k, v in ROWS:
            if pp['key'] != p['key']: continue
            tin = v['inc'] + v['wind']; Aflex = round(v['flexU'] * (1 + v['over']), -3)
            Aspend = v['fixed'] + v['ess'] + Aflex + round(v['wind'] * mpc, -3) + v['shock']
            Aleft = Aacc + tin - Aspend; Aman = (max(0, Aleft) * manual // 10000) * 10000; Aacc = Aleft - Aman; Asav += Aman
            Bflex = round(Aflex - rr * max(0, Aflex - v['flexP']), -3)
            Bspend = v['fixed'] + v['ess'] + Bflex + round(v['wind'] * (1 - boost) * mpc, -3) + v['shock']
            sw = v['sweep'] if v['dec'] == 'Đồng ý' else 0; bo = (v['wind'] * boost // 10000) * 10000
            pre = Bacc + tin - Bspend - sw - bo; w = min(max(0, -pre), Bsav + sw + bo); Bacc = pre + w; Bsav += sw + bo - w
            inc += tin; Asp += Aspend; Bsp += Bspend; wd += w
        out[p['key']] = dict(inc=inc, A=inc - Asp, B=inc - Bsp, Asav=Asav, Bsav=Bsav, wd=wd)
    return out
base = sim(0.4)
NOTE = {}
for p in R['personas']:
    x = base[p['key']]; k = p['key']
    NOTE[k] = {
     'P1': f"Chi lố tối muộn là vấn đề chính. Có Dossier, chi linh hoạt giảm và tiết kiệm ròng tăng {x['B']-x['A']:,.0f} đ. Tháng 12 vẫn phải rút lại {x['wd']:,.0f} đ vì chi lố nhiều hơn phần đã gửi.",
     'P2': f"Chi khá chặt nên Dossier giúp ít ({x['B']-x['A']:,.0f} đ). Lợi ích chính là tiền tháng 1 vào tiết kiệm ngay thay vì nằm trong tài khoản.",
     'P3': f"Người hay mua theo sale được lợi nhiều nhất: {x['B']-x['A']:,.0f} đ, nhờ kéo chi mua sắm về kế hoạch và gửi một nửa học bổng vào gói tăng tốc. Dù chọn Để sau ở tháng 12.",
     'P4': f"Ít chi lố nên phần tăng chủ yếu từ gói tăng tốc khi bán đồ cũ ({x['B']-x['A']:,.0f} đ).",
     'P5': f"Thu nhập không đủ cho ngân sách: Dossier gần như không giúp tiết kiệm thêm ({x['B']-x['A']:,.0f} đ). Vấn đề là thu nhập, không phải hành vi.",
     'P6': f"Chi bất ngờ 300.000 đ được trả từ Quỹ bất ngờ thay vì vay. Tiết kiệm ròng tăng {x['B']-x['A']:,.0f} đ.",
    }[k]
for k, rr in TH.items(): put(th, rr, 16, NOTE[k], wrap=True); th.row_dimensions[rr].height = 46
r = TOT + 2; th.cell(r, 1, 'Trả lời: Dossier có thực sự giúp tiết kiệm không?').font = f_b; r += 1
grid = {rr: sim(rr) for rr in (0, 0.2, 0.4, 0.6, 0.8)}
tot = lambda g: sum(v['B'] - v['A'] for v in g.values())
nob = sim(0, boost=0)
for t in [f"Có, nhưng phụ thuộc vào việc người dùng có chi theo kế hoạch hay không. Với giả định chính (40%), 6 người tiết kiệm thêm tổng {tot(grid[0.4]):,.0f} đ trong 2 tháng.",
          f"Nếu Dossier không thay đổi hành vi chi (0%) và người dùng không gửi gói tăng tốc nào, phần tiết kiệm thêm là {tot(nob):,.0f} đ: tiền chỉ chuyển từ tài khoản sang sổ tiết kiệm rồi bị rút lại khi thiếu. Gửi tự động không tự tạo ra tiết kiệm.",
          f"Phần tạo ra tiết kiệm thật đến từ hai chỗ: kéo chi linh hoạt về kế hoạch (kiểm tra lúc thanh toán, hạn mức mỗi ngày) và giữ lại tiền thưởng trước khi bị tiêu (gói tăng tốc).",
          "Dossier giúp nhiều nhất cho người hay chi lố (P1, P3) và gần như không giúp người có thu nhập thấp hơn nhu cầu (P5).",
          "Cần đo ở vòng test sau: chi tiêu linh hoạt thật của người dùng trước và sau khi có kiểm tra lúc thanh toán, để thay giả định 40% bằng số đo được."]:
    c = th.cell(r, 1, '• ' + t); c.font = f_n; c.alignment = Alignment(wrap_text=True, vertical='top'); th.merge_cells(start_row=r, start_column=1, end_row=r, end_column=16); th.row_dimensions[r].height = 30; r += 1

# ---------------- Độ nhạy ----------------
dn = wb.create_sheet('Độ nhạy')
title(dn, 'Độ nhạy: tiết kiệm thêm nhờ Dossier (B − A, cộng 2 tháng)', 'Tính bằng script cùng quy tắc với sheet Mô phỏng. Hàng 40% / 50% khớp với giả định chính.')
head(dn, 4, ['Mức kéo chi về kế hoạch (r)'] + [p['key'] for p in R['personas']] + ['Cả 6 người'], [26] + [13] * 7)
r = 5
for rr, g in grid.items():
    put(dn, r, 1, rr, fmt='0%')
    for j, p in enumerate(R['personas']): put(dn, r, 2 + j, g[p['key']]['B'] - g[p['key']]['A'], fmt=VND)
    put(dn, r, 8, tot(g), f_b, VND, fill=fill_good if rr == 0.4 else None); r += 1
r += 1; dn.cell(r, 1, 'Nếu người dùng không gửi gói tăng tốc nào (tiền thưởng bị tiêu như không có Dossier)').font = f_b; r += 1
head(dn, r, ['Mức kéo chi về kế hoạch (r)'] + [p['key'] for p in R['personas']] + ['Cả 6 người']); r += 1
for rr in (0, 0.4, 0.8):
    g = sim(rr, boost=0); put(dn, r, 1, rr, fmt='0%')
    for j, p in enumerate(R['personas']): put(dn, r, 2 + j, g[p['key']]['B'] - g[p['key']]['A'], fmt=VND)
    put(dn, r, 8, tot(g), f_b, VND); r += 1
json.dump({k: v for k, v in base.items()}, open('compare_base.json', 'w'), indent=1)
for ws in wb.worksheets: ws.sheet_view.zoomScale = 90
wb.save(OUT); print('saved'); print({k: (v['A'], v['B'], v['B'] - v['A'], v['wd']) for k, v in base.items()}); print('grid', {k: tot(g) for k, g in grid.items()}, 'noboost r0', tot(nob))
