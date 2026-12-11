import json, sys, datetime as dt
from openpyxl import Workbook
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from openpyxl.comments import Comment
from openpyxl.utils import get_column_letter as L

R = json.load(open(sys.argv[1], encoding='utf-8')); OUT = sys.argv[2]
wb = Workbook()
F = 'Arial'
f_in = Font(name=F, color='0000FF'); f_eng = Font(name=F, color='7030A0'); f_link = Font(name=F, color='008000'); f_n = Font(name=F)
f_h = Font(name=F, bold=True, color='FFFFFF'); f_b = Font(name=F, bold=True); f_t = Font(name=F, bold=True, size=14)
fill_h = PatternFill('solid', fgColor='3B2F7A'); fill_key = PatternFill('solid', fgColor='FFFF00'); fill_sec = PatternFill('solid', fgColor='E8E4FB')
thin = Side(style='thin', color='D0CCE8'); box = Border(left=thin, right=thin, top=thin, bottom=thin)
VND = '#,##0 "đ";(#,##0 "đ");-'; PCT = '0.0%;(0.0%);-'; DATE = 'dd/mm/yyyy'; MON = 'mm/yyyy'
LEVEL = {'easy': 'Nhẹ nhàng', 'balanced': 'Cân bằng', 'ambitious': 'Quyết tâm'}
DEC = {'accept': 'Đồng ý', 'decline': 'Để sau'}
def d(m, day=1): return dt.date(int(m[:4]), int(m[5:]), day)

def head(ws, row, cols, widths=None):
    for i, c in enumerate(cols, 1):
        x = ws.cell(row, i, c); x.font = f_h; x.fill = fill_h; x.alignment = Alignment(wrap_text=True, vertical='center'); x.border = box
    ws.row_dimensions[row].height = 32
    if widths:
        for i, w in enumerate(widths, 1): ws.column_dimensions[L(i)].width = w
def put(ws, r, c, v, font=f_n, fmt=None, wrap=False):
    x = ws.cell(r, c, v); x.font = font; x.border = box
    if fmt: x.number_format = fmt
    if wrap: x.alignment = Alignment(wrap_text=True, vertical='top')
    return x
def title(ws, t, sub):
    ws['A1'] = t; ws['A1'].font = f_t; ws['A2'] = sub; ws['A2'].font = Font(name=F, italic=True, color='555555')

# ================= 1. Giả định =================
ga = wb.active; ga.title = 'Giả định'
title(ga, 'Dossier v2: mô phỏng tiết kiệm 2 tháng cho 6 kiểu người dùng', 'Nhóm 10, FTU2, Design Thinking. Số liệu giả lập để kiểm thử protocol, không phải dữ liệu khách hàng thật.')
ga['A4'] = 'Cách đọc màu'; ga['A4'].font = f_b
for i, (txt, fo, fi) in enumerate([('Chữ xanh dương: số đầu vào, sửa được', f_in, None), ('Chữ đen: công thức Excel, tự tính lại', f_n, None),
        ('Chữ tím: kết quả lấy từ engine Dossier (SAGE v2) chạy trong demo', f_eng, None), ('Chữ xanh lá: lấy từ sheet khác', f_link, None), ('Nền vàng: giả định chính', f_n, fill_key)]):
    c = ga.cell(5 + i, 1, txt); c.font = fo
    if fi: c.fill = fi
r = 11; ga.cell(r, 1, 'Thông số mô phỏng').font = f_b; r += 1
head(ga, r, ['Thông số', 'Giá trị', 'Ghi chú'], [44, 18, 90]); r += 1
PARAM = {}
params = [
    ('m1', 'Tháng 1 mô phỏng', d('2026-12'), MON, 'Tháng bắt đầu dùng Dossier. Thiết lập lần đầu (12 câu hỏi; tiền vào do ngân hàng cung cấp).'),
    ('m2', 'Tháng 2 mô phỏng', d('2027-01'), MON, 'Thiết lập lại đầu tháng (11 câu, điền sẵn theo tháng trước).'),
    ('end', 'Ngày chốt kết quả', d('2027-02'), MON, 'Kết quả "sau 2 tháng" chốt vào ngày tiền vào tài khoản của tháng 3 (02/2027), trước lần gửi thứ ba.'),
    ('round', 'Làm tròn phần dư xuống', 10000, VND, 'Engine làm tròn phần dư và từng khoản phân bổ xuống bội số 10.000 đ.'),
    ('bufpct', 'Tỷ lệ phần dư đề xuất cho Quỹ bất ngờ', 0.3, PCT, 'Đề xuất tối đa 30% phần dư mỗi tháng, cho đến khi quỹ đủ 1 tháng chi thiết yếu (cố định + thiết yếu + học tập + giao thông).'),
    ('easy', 'Hệ số ngân sách linh hoạt: Nhẹ nhàng', 1.0, '0.00', 'Giữ nguyên ngân sách giải trí, mua sắm, ăn vặt người dùng khai.'),
    ('balanced', 'Hệ số ngân sách linh hoạt: Cân bằng', 0.9, '0.00', 'Bớt 10% khoản linh hoạt (làm tròn xuống 10.000 đ).'),
    ('ambitious', 'Hệ số ngân sách linh hoạt: Quyết tâm', 0.8, '0.00', 'Bớt 20% khoản linh hoạt.'),
    ('food', 'Tiền ăn tối thiểu mỗi tháng khi thuê trọ', 1200000, VND, 'Đủ sống trước: 40.000 đ/ngày × 30 ngày (2 bữa đơn giản cho sinh viên ở TP.HCM). Nếu người dùng thuê trọ (tiền nhà > 0) và khai tiền ăn thấp hơn, engine nâng lên mức này và lấy bớt từ phần để dành. Ở cùng gia đình thì không áp.'),
]
for key, name, val, fmt, note in params:
    put(ga, r, 1, name); c = put(ga, r, 2, val, f_in, fmt); c.fill = fill_key; put(ga, r, 3, note, wrap=True); PARAM[key] = f"'Giả định'!$B${r}"; r += 1
r += 1; ga.cell(r, 1, 'Sản phẩm tiết kiệm dùng trong demo').font = f_b; r += 1
head(ga, r, ['Mã', 'Sản phẩm', 'Kỳ hạn (tháng)', 'Lãi suất/năm', 'Gửi tối thiểu', 'Lãi khi rút trước hạn/năm']); r += 1
P0 = r
for p in R['products']:
    put(ga, r, 1, p['id'], f_in); put(ga, r, 2, p['name'], f_in); put(ga, r, 3, p['months'], f_in, '0'); put(ga, r, 4, p['rate'], f_in, '0.0%')
    put(ga, r, 5, p['minDeposit'], f_in, VND); put(ga, r, 6, p['earlyRate'], f_in, '0.0%'); r += 1
P1 = r - 1
ga.cell(r, 1, 'Nguồn: bảng sản phẩm giả lập trong demo (src/template.html), đặt gần mức lãi tiết kiệm online phổ biến cuối 2026. Không phải biểu lãi chính thức của ngân hàng nào.').font = Font(name=F, italic=True, color='555555'); r += 2
PRODRANGE = lambda col: f"'Giả định'!${col}${P0}:${col}${P1}"
ga.cell(r, 1, 'Giả định về hành vi và cách tính').font = f_b; r += 1
rules = [
    'Dossier không đọc lịch sử giao dịch. Mọi ngân sách là số người dùng tự khai ở bước thiết lập (sheet Input).',
    'Khi tiền vào tài khoản, ứng dụng trên máy thấy số dư đủ và Dossier đề xuất gửi đúng phần dư = tiền về − cố định − ngân sách các hạng mục − khoản sự kiện. Tiền chỉ chuyển khi người dùng bấm Đồng ý; chọn Để sau thì không gửi gì trong tháng đó.',
    'Phần gửi chia làm hai: Quỹ bất ngờ (kỳ hạn 1 tháng, rút ngay được) và các mục tiêu. Phần cho mục tiêu chia theo số tiền còn thiếu mỗi tháng của từng mục tiêu (còn thiếu ÷ số tháng).',
    'Mỗi mục tiêu được gửi vào sản phẩm giúp đạt mục tiêu sớm nhất, với điều kiện khoản gửi mỗi tháng ≥ mức gửi tối thiểu. Mỗi lần gửi mở một sổ mới (gửi bậc thang).',
    'Lãi tính đơn. Sổ giữ đủ kỳ hạn hưởng lãi kỳ hạn; rút trước hạn chỉ hưởng lãi không kỳ hạn 0,2%/năm. Lãi tiền gửi của cá nhân không chịu thuế TNCN. Không có phí.',
    'Chi tiêu thiết yếu, học tập, giao thông, cố định đúng bằng ngân sách. Chi linh hoạt thực tế = ngân sách linh hoạt × hệ số thực tế (cột trong sheet Input). Tiêu lố hay tiêu ít không làm đổi số tiền đã gửi, chỉ đổi số dư còn lại trong tài khoản thanh toán.',
    'Tiền còn dư cuối tháng trong tài khoản thanh toán không được tự gửi đi; nó ở lại tài khoản của người dùng.',
    'Mô phỏng chỉ tính phần để dành theo kế hoạch mỗi tháng. Gói tăng tốc mục tiêu (gửi thêm khi tài khoản có tiền dư) không được dùng, nên kết quả là mức tối thiểu.',
    '"Dự kiến đủ" giả định từ tháng 3 trở đi người dùng giữ nguyên kế hoạch của tháng 2 và đồng ý gửi mỗi tháng. "Hạn" = tháng 1 + số tháng người dùng đặt − 1.',
    'Số dư mục tiêu trong kết quả là tiền gốc đã gửi. Lãi ghi riêng: lãi nếu giữ đến đáo hạn, và lãi nếu rút hết vào ngày chốt.',
]
for t in rules:
    c = ga.cell(r, 1, '• ' + t); c.font = f_n; c.alignment = Alignment(wrap_text=True, vertical='top'); ga.merge_cells(start_row=r, start_column=1, end_row=r, end_column=3); ga.row_dimensions[r].height = 30; r += 1

# ================= 2. Người dùng =================
nd = wb.create_sheet('Người dùng')
title(nd, 'Sáu kiểu người dùng thử', 'Mỗi người đại diện một tình huống cần kiểm tra trong protocol.')
head(nd, 4, ['Mã', 'Người dùng', 'Mô tả', 'Kiểm tra điều gì', 'Quỹ bất ngờ ban đầu', 'Mục tiêu', 'Số tiền mục tiêu', 'Số tháng muốn đạt', 'Hạn đạt (tháng)'], [6, 30, 48, 48, 16, 22, 16, 12, 13])
WHY = {'P1': 'Trường hợp chuẩn: thu nhập đều, đồng ý cả 2 tháng, có 2 mục tiêu.', 'P2': 'Thu nhập lên xuống: tháng thiếu thì không gửi, tháng dư thì gửi nhiều.',
       'P3': 'Người dùng chọn "Để sau" tháng 1 vì mùa sale: Dossier không ép, tháng sau hỏi lại.', 'P4': 'Không tốn tiền nhà: phần dư lớn, có thêm tiền vào Quỹ bất ngờ.',
       'P5': 'Khai ngân sách vượt tiền về: Dossier không gửi gì, cảnh báo và để người dùng tự sửa số tháng sau.', 'P6': 'Rút Quỹ bất ngờ giữa tháng 2 để sửa xe: rút ngay, mục tiêu không bị đụng tới.'}
r = 5; GOALROW = {}
for p in R['personas']:
    for j, g in enumerate(p['goals']):
        put(nd, r, 1, p['key']); put(nd, r, 2, p['name'] if j == 0 else ''); put(nd, r, 3, p['profile'] if j == 0 else '', wrap=True); put(nd, r, 4, WHY[p['key']] if j == 0 else '', wrap=True)
        put(nd, r, 5, p['startBuffer'] if j == 0 else None, f_in, VND); put(nd, r, 6, g['name'], f_in); put(nd, r, 7, g['amount'], f_in, VND); put(nd, r, 8, g['months'], f_in, '0')
        put(nd, r, 9, f"=EDATE({PARAM['m1']},H{r}-1)", fmt=MON); GOALROW[(p['key'], g['id'])] = r
        nd.row_dimensions[r].height = 45 if j == 0 else 18; r += 1
    if p['key'] not in [k for k, _ in GOALROW if False]: pass
STARTBUF = {p['key']: f"'Người dùng'!$E${GOALROW[(p['key'], p['goals'][0]['id'])]}" for p in R['personas']}
nd.freeze_panes = 'C5'

# ================= 3. Input =================
ip = wb.create_sheet('Input')
title(ip, 'Input: số người dùng tự khai mỗi tháng', 'Mỗi dòng là một lần thiết lập tháng. Đây là toàn bộ dữ liệu Dossier biết.')
cats = R['cats']
cols = ['Mã', 'Tháng', 'Ngày tiền vào tài khoản (giả định, Dossier không hỏi)', 'Tiền về', 'Tiền nhà', 'Điện, nước', 'Điện thoại, internet'] + [c['name'] + (' (linh hoạt)' if c['flex'] else '') for c in cats] + \
       ['Sự kiện trong tháng', 'Chi thêm cho sự kiện', 'Mức kế hoạch', 'Có Quỹ bất ngờ?', 'Thêm vào quỹ mỗi tháng', 'Quyết định khi Dossier đề xuất gửi', 'Lý do (nếu Để sau)', 'Chi linh hoạt thực tế so với ngân sách', 'Rút Quỹ bất ngờ trong tháng', 'Lý do rút']
head(ip, 4, cols, [6, 10, 12, 14, 13, 12, 13] + [14] * len(cats) + [18, 14, 13, 11, 14, 14, 22, 16, 14, 22])
r = 5; IN = {}
for p in R['personas']:
    for k, m in enumerate(p['months']):
        a = m['ans']; v = [p['key'], d(m['month']), d(m['month'], a['payday']), a['income'], a['fixed'].get('rent', 0), a['fixed'].get('power', 0), a['fixed'].get('phone', 0)] + \
            [a['cats'][c['id']] for c in cats] + [', '.join(a.get('events', [])) or 'Không', a.get('eventAmt', 0), LEVEL[m['level']], 'Có' if a.get('bufferYes', True) else 'Không', a.get('bufferExtra', 0),
            DEC[m['decision']], m['reason'], p['months'][k]['flexActual'] / p['months'][k]['flexBudget'] if p['months'][k]['flexBudget'] else 1, m['withdraw'], m['withdrawWhy']]
        for i, x in enumerate(v, 1):
            fmt = MON if i == 2 else DATE if i == 3 else PCT if i == len(cols) - 2 else VND if isinstance(x, (int, float)) else None
            put(ip, r, i, x, f_n if i <= 2 else f_in, fmt)
        IN[(p['key'], k)] = r; r += 1
ip.freeze_panes = 'C5'
ci = {name: i + 1 for i, name in enumerate(cols)}
def icol(name): return L(ci[name])

# ================= 4. Tính toán tháng =================
tt = wb.create_sheet('Tính toán tháng')
title(tt, 'Tính toán mỗi tháng (công thức theo đúng quy tắc của engine)', 'Cột tím: phân bổ cho mục tiêu và sản phẩm, do engine Dossier chạy trong demo. Các cột còn lại là công thức.')
tcols = ['Mã', 'Tháng', 'Tiền về', 'Cố định', 'Ngân sách thiết yếu (thiết yếu + học tập + giao thông)', 'Ngân sách linh hoạt sau hệ số', 'Sự kiện', 'Tổng chi theo kế hoạch',
         'Phần dư trước làm tròn', 'Phần dư đề xuất gửi', 'Quỹ bất ngờ trước lần gửi', '1 tháng chi thiết yếu', 'Đề xuất cho quỹ', 'Gửi vào Quỹ bất ngờ', 'Gửi cho mục tiêu',
         'Thực gửi (nếu Đồng ý)', 'Rút quỹ trong tháng', 'Quỹ bất ngờ cuối tháng', 'Mức tiêu linh hoạt mỗi ngày', 'Chi linh hoạt thực tế', 'Tiêu lố (+) / tiết kiệm thêm (−) so với ngân sách',
         'Chênh lệch TK thanh toán cuối tháng (âm = thiếu tiền, phải rút quỹ hoặc cắt chi)', 'Kiểm tra: phần dư khớp engine']
head(tt, 4, tcols, [6, 10, 14, 13, 18, 16, 12, 15, 15, 15, 15, 14, 14, 14, 14, 15, 13, 15, 14, 15, 18, 18, 14])
flexcols = [icol(c['name'] + ' (linh hoạt)') for c in cats if c['flex']]; esscols = [icol(c['name']) for c in cats if not c['flex']]
r = 5; TT = {}
for p in R['personas']:
    for k, m in enumerate(p['months']):
        i = IN[(p['key'], k)]; I = lambda c: f"Input!{c}{i}"
        lv = I(icol('Mức kế hoạch'))
        scale = f"IF({lv}=\"Nhẹ nhàng\",{PARAM['easy']},IF({lv}=\"Cân bằng\",{PARAM['balanced']},{PARAM['ambitious']}))"
        put(tt, r, 1, f"=Input!A{i}", f_link); put(tt, r, 2, f"=Input!B{i}", f_link, MON); put(tt, r, 3, f"={I(icol('Tiền về'))}", f_link, VND)
        put(tt, r, 4, f"=SUM(Input!E{i}:G{i})", fmt=VND)
        food = I(icol([c['name'] for c in cats if c['id'] == 'thiet_yeu'][0]))
        put(tt, r, 5, '=' + '+'.join(I(c) for c in esscols) + f"+IF({I(icol('Tiền nhà'))}>0,MAX(0,{PARAM['food']}-{food}),0)", fmt=VND)
        put(tt, r, 6, '=' + '+'.join(f"FLOOR({I(c)}*{scale},{PARAM['round']})" for c in flexcols), fmt=VND)
        put(tt, r, 7, f"={I(icol('Chi thêm cho sự kiện'))}", f_link, VND)
        put(tt, r, 8, f"=D{r}+E{r}+F{r}+G{r}", fmt=VND); put(tt, r, 9, f"=C{r}-H{r}", fmt=VND)
        put(tt, r, 10, f"=IF(I{r}<=0,0,FLOOR(I{r},{PARAM['round']}))", fmt=VND)
        put(tt, r, 11, f"={STARTBUF[p['key']]}" if k == 0 else f"=R{r-1}", f_link, VND)
        put(tt, r, 12, f"=D{r}+E{r}", fmt=VND)
        put(tt, r, 13, f"=MIN(MAX(0,L{r}-K{r}),FLOOR(J{r}*{PARAM['bufpct']},{PARAM['round']}))", fmt=VND)
        put(tt, r, 14, f"=IF({I(icol('Có Quỹ bất ngờ?'))}=\"Có\",MIN(J{r},M{r}+{I(icol('Thêm vào quỹ mỗi tháng'))}),0)", fmt=VND)
        put(tt, r, 15, f"=J{r}-N{r}", fmt=VND)
        acc = f"AND({I(icol('Quyết định khi Dossier đề xuất gửi'))}=\"Đồng ý\",J{r}>0)"
        put(tt, r, 16, f"=IF({acc},J{r},0)", fmt=VND)
        put(tt, r, 17, f"={I(icol('Rút Quỹ bất ngờ trong tháng'))}", f_link, VND)
        put(tt, r, 18, f"=K{r}+IF({acc},N{r},0)-MIN(Q{r},K{r}+IF({acc},N{r},0))", fmt=VND)
        put(tt, r, 19, f"=FLOOR(F{r}/DAY(EOMONTH(B{r},0)),1000)", fmt=VND)
        put(tt, r, 20, f"=ROUND(F{r}*{I(icol('Chi linh hoạt thực tế so với ngân sách'))},-3)", fmt=VND)
        put(tt, r, 21, f"=T{r}-F{r}", fmt=VND)
        put(tt, r, 22, f"=C{r}-D{r}-E{r}-G{r}-T{r}-P{r}+MIN(Q{r},K{r}+IF({acc},N{r},0))", fmt=VND)
        eng = put(tt, r, 23, f"=IF(J{r}={m['surplus']},\"Khớp\",\"Lệch\")")
        eng.comment = Comment(f"Engine Dossier tính phần dư = {m['surplus']:,} đ, gửi Quỹ bất ngờ = {m['toBuffer']:,} đ.", 'Dossier')
        TT[(p['key'], k)] = r; r += 1
tt.freeze_panes = 'C5'
# engine allocation per goal, under the main table
r += 1; tt.cell(r, 1, 'Phân bổ cho từng mục tiêu (engine Dossier)').font = f_b; r += 1
head(tt, r, ['Mã', 'Tháng', 'Mục tiêu', 'Đề xuất gửi', 'Sản phẩm', 'Số tháng để đủ (theo engine, tính từ tháng này)', 'Đã gửi thật?']); r += 1
for p in R['personas']:
    for k, m in enumerate(p['months']):
        for g in m['goals']:
            put(tt, r, 1, p['key']); put(tt, r, 2, d(m['month']), fmt=MON); put(tt, r, 3, g['name']); put(tt, r, 4, g['monthly'], f_eng, VND)
            put(tt, r, 5, next(x['name'] for x in R['products'] if x['id'] == g['productId']) if g['monthly'] > 0 else 'Không gửi', f_eng)
            put(tt, r, 6, g['monthsToGoal'] if g['monthsToGoal'] >= 0 else 'Chưa đủ tiền', f_eng, '0'); put(tt, r, 7, 'Có' if m['accepted'] and g['monthly'] > 0 else 'Không'); r += 1

# ================= 5. Các lần gửi =================
dg = wb.create_sheet('Các lần gửi')
title(dg, 'Các lần gửi tiết kiệm (mỗi lần gửi là một sổ mới)', 'Lãi tính theo bảng sản phẩm ở sheet Giả định.')
head(dg, 4, ['Mã', 'Ngày gửi', 'Gửi vào', 'Mã sản phẩm', 'Sản phẩm', 'Kỳ hạn (tháng)', 'Lãi suất/năm', 'Số tiền gửi', 'Ngày đáo hạn', 'Lãi nếu giữ đến đáo hạn', 'Số tháng đã giữ đến ngày chốt', 'Lãi nếu rút hết vào ngày chốt'],
     [6, 12, 22, 10, 22, 10, 11, 14, 13, 15, 14, 15])
r = 5; D0 = r
for p in R['personas']:
    for dp in p['deposits']:
        k = p['months'].index(next(x for x in p['months'] if x['month'] == dp['month'])); t = TT[(p['key'], k)]
        put(dg, r, 1, p['key']); put(dg, r, 2, f"=Input!C{IN[(p['key'], k)]}", f_link, DATE); put(dg, r, 3, dp['target']); put(dg, r, 4, dp['productId'], f_eng)
        put(dg, r, 5, f"=INDEX({PRODRANGE('B')},MATCH(D{r},{PRODRANGE('A')},0))"); put(dg, r, 6, f"=INDEX({PRODRANGE('C')},MATCH(D{r},{PRODRANGE('A')},0))", fmt='0')
        put(dg, r, 7, f"=INDEX({PRODRANGE('D')},MATCH(D{r},{PRODRANGE('A')},0))", fmt='0.0%')
        put(dg, r, 8, f"='Tính toán tháng'!N{t}" if dp['target'] == 'Quỹ bất ngờ' else dp['amount'], f_link if dp['target'] == 'Quỹ bất ngờ' else f_eng, VND)
        put(dg, r, 9, f"=IF(F{r}=0,\"Không kỳ hạn\",EDATE(B{r},F{r}))", fmt=DATE)
        put(dg, r, 10, f"=ROUND(H{r}*G{r}*IF(F{r}=0,12,F{r})/12,0)", fmt=VND)
        put(dg, r, 11, f"=(YEAR({PARAM['end']})-YEAR(B{r}))*12+MONTH({PARAM['end']})-MONTH(B{r})", fmt='0')
        early = f"INDEX({PRODRANGE('F')},MATCH(D{r},{PRODRANGE('A')},0))"
        put(dg, r, 12, f"=ROUND(IF(F{r}=0,H{r}*G{r}*K{r}/12,IF(K{r}>=F{r},H{r}*(G{r}*F{r}/12+{early}*(K{r}-F{r})/12),H{r}*{early}*K{r}/12)),0)", fmt=VND)
        r += 1
D1 = r - 1
dg.freeze_panes = 'C5'
DR = lambda col: f"'Các lần gửi'!${col}${D0}:${col}${D1}"

# ================= 6. Kết quả sau 2 tháng =================
kq = wb.create_sheet('Kết quả sau 2 tháng')
title(kq, 'Kết quả sau 2 tháng: từng mục tiêu và Quỹ bất ngờ', 'Chốt vào ngày tiền vào tài khoản của tháng 02/2027.')
head(kq, 4, ['Mã', 'Người dùng', 'Mục tiêu', 'Số tiền mục tiêu', 'Đã gửi (gốc)', 'Tiến độ', 'Còn thiếu', 'Gửi mỗi tháng từ tháng 3', 'Sản phẩm từ tháng 3', 'Dự kiến đủ', 'Hạn đạt', 'Kịp hạn?', 'Lãi nếu giữ đến đáo hạn', 'Lãi nếu rút vào ngày chốt'],
     [6, 30, 22, 15, 15, 10, 15, 15, 20, 12, 12, 16, 15, 15])
r = 5; KQ = {}
for p in R['personas']:
    first = r
    for g in p['proj']:
        gr = GOALROW[(p['key'], g['id'])]
        put(kq, r, 1, p['key']); put(kq, r, 2, p['name'] if r == first else ''); put(kq, r, 3, g['name'])
        put(kq, r, 4, f"='Người dùng'!G{gr}", f_link, VND)
        put(kq, r, 5, f"=SUMIFS({DR('H')},{DR('A')},A{r},{DR('C')},C{r})", fmt=VND)
        put(kq, r, 6, f"=IF(D{r}=0,0,E{r}/D{r})", fmt=PCT); put(kq, r, 7, f"=MAX(0,D{r}-E{r})", fmt=VND)
        put(kq, r, 8, g['nextMonthly'], f_eng, VND); put(kq, r, 9, next(x['name'] for x in R['products'] if x['id'] == g['nextProduct']) if g['nextMonthly'] > 0 else 'Không gửi', f_eng)
        put(kq, r, 10, d(g['reach']) if g['reach'] and g['reach'] != 'Đã đủ' else (g['reach'] or 'Không đạt với mức này'), f_eng, MON)
        put(kq, r, 11, f"='Người dùng'!I{gr}", f_link, MON)
        put(kq, r, 12, f"=IF(E{r}>=D{r},\"Đã đủ\",IF(ISNUMBER(J{r}),IF(J{r}<=K{r},\"Kịp hạn\",\"Chậm \"&((YEAR(J{r})-YEAR(K{r}))*12+MONTH(J{r})-MONTH(K{r}))&\" tháng\"),\"Không kịp\"))")
        put(kq, r, 13, f"=SUMIFS({DR('J')},{DR('A')},A{r},{DR('C')},C{r})", fmt=VND); put(kq, r, 14, f"=SUMIFS({DR('L')},{DR('A')},A{r},{DR('C')},C{r})", fmt=VND)
        r += 1
    t2 = TT[(p['key'], len(p['months']) - 1)]
    put(kq, r, 1, p['key']); put(kq, r, 2, ''); put(kq, r, 3, 'Quỹ bất ngờ'); put(kq, r, 4, None)
    put(kq, r, 5, f"='Tính toán tháng'!R{t2}", f_link, VND).comment = Comment('Số dư cuối kỳ = ban đầu + các lần gửi − tiền đã rút.', 'Dossier')
    for c in (6, 7, 8, 9, 10, 11): put(kq, r, c, None)
    put(kq, r, 12, 'Rút ngay khi cần')
    keep = f"IF(SUMIFS({DR('H')},{DR('A')},A{r},{DR('C')},C{r})=0,0,MIN(1,E{r}/SUMIFS({DR('H')},{DR('A')},A{r},{DR('C')},C{r})))"
    put(kq, r, 13, f"=ROUND(SUMIFS({DR('J')},{DR('A')},A{r},{DR('C')},C{r})*{keep},0)", fmt=VND).comment = Comment('Chỉ tính lãi trên phần còn trong quỹ (đã trừ tiền rút).', 'Dossier')
    put(kq, r, 14, f"=ROUND(SUMIFS({DR('L')},{DR('A')},A{r},{DR('C')},C{r})*{keep},0)", fmt=VND)
    for c in range(1, 15): kq.cell(r, c).fill = fill_sec
    KQ[p['key']] = (first, r); r += 1
kq.freeze_panes = 'D5'

# ================= 7. Tổng hợp =================
th = wb.create_sheet('Tổng hợp', 0)
title(th, 'Tổng hợp: input và output sau 2 tháng', 'Chi tiết ở các sheet sau. Xem giả định ở sheet "Giả định".')
head(th, 4, ['Mã', 'Người dùng', 'Tiền về 2 tháng', 'Mức kế hoạch', 'Số lần đồng ý gửi', 'Tổng đã gửi tiết kiệm', 'Tỷ lệ tiết kiệm / tiền về', 'Trong đó: cho mục tiêu', 'Quỹ bất ngờ cuối kỳ',
     'Đã rút khỏi quỹ', 'Số mục tiêu', 'Mục tiêu kịp hạn hoặc đã đủ', 'Lãi nếu giữ đến đáo hạn', 'Chênh lệch TK thanh toán 2 tháng (âm = thiếu)', 'Nhận xét'],
     [6, 30, 15, 13, 11, 15, 12, 15, 15, 13, 9, 13, 14, 17, 70])
NOTE = {
 'P1': 'Gửi đều 370.000 đ/tháng. Vé concert kịp hạn. Quà sinh nhật mẹ chậm 1 tháng vì phần dư phải chia cho 2 mục tiêu và quỹ: muốn kịp thì đổi sang mức Quyết tâm hoặc tạm giảm Quỹ bất ngờ.',
 'P2': 'Tháng 12 thu 3,2 triệu, thấp hơn ngân sách khai, nên Dossier không gửi gì. Tháng 1 thu 5 triệu, gửi 1,56 triệu. Thu nhập không đều vẫn dùng được vì mỗi tháng thiết lập lại.',
 'P3': 'Chọn Để sau ở tháng 12 (mùa sale): không có đồng nào bị chuyển, đúng nguyên tắc người dùng quyết. Phần dư chỉ khoảng 400.000 đ nên hai mục tiêu đều không kịp hạn: cần giảm ngân sách mua sắm hoặc kéo dài thời hạn.',
 'P4': 'Không tốn tiền nhà nên tỷ lệ tiết kiệm cao nhất (gần 40%). Mục tiêu Tai nghe 3 tháng đặt quá gấp nên chậm 2 tháng dù gửi nhiều; Chuyến đi Nhật chậm 2 tháng.',
 'P5': 'Tháng 12 tổng ngân sách vượt tiền về 250.000 đ, Dossier không gửi gì và cảnh báo. Tháng 1 tự giảm ngân sách và chọn Quyết tâm, chỉ dư 40.000 đ. Mục tiêu học phí không khả thi với thu nhập này: Dossier nên gợi ý kéo dài thời hạn.',
 'P6': 'Xe hỏng giữa tháng 1: rút 300.000 đ từ Quỹ bất ngờ ngay, mục tiêu Đổi xe máy không bị đụng tới. Mục tiêu 8 triệu trong 12 tháng là quá lớn so với phần dư 340.000 đ/tháng.',
}
r = 5
for p in R['personas']:
    ks = [IN[(p['key'], k)] for k in range(len(p['months']))]; ts = [TT[(p['key'], k)] for k in range(len(p['months']))]; a, b = KQ[p['key']]
    put(th, r, 1, p['key']); put(th, r, 2, p['name'])
    put(th, r, 3, '=' + '+'.join(f"Input!D{i}" for i in ks), f_link, VND)
    lv = [LEVEL[m['level']] for m in p['months']]; put(th, r, 4, lv[0] if lv[0] == lv[1] else f"{lv[0]} → {lv[1]}")
    put(th, r, 5, '=' + '+'.join(f"IF('Tính toán tháng'!P{t}>0,1,0)" for t in ts), fmt='0')
    put(th, r, 6, '=' + '+'.join(f"'Tính toán tháng'!P{t}" for t in ts), f_link, VND)
    put(th, r, 7, f"=IF(C{r}=0,0,F{r}/C{r})", fmt=PCT)
    put(th, r, 8, f"=SUM('Kết quả sau 2 tháng'!E{a}:E{b-1})", f_link, VND)
    put(th, r, 9, f"='Kết quả sau 2 tháng'!E{b}", f_link, VND)
    put(th, r, 10, '=' + '+'.join(f"MIN('Tính toán tháng'!Q{t},'Tính toán tháng'!K{t}+IF('Tính toán tháng'!P{t}>0,'Tính toán tháng'!N{t},0))" for t in ts), fmt=VND)
    put(th, r, 11, b - a, fmt='0')
    put(th, r, 12, f"=COUNTIF('Kết quả sau 2 tháng'!L{a}:L{b-1},\"Kịp hạn\")+COUNTIF('Kết quả sau 2 tháng'!L{a}:L{b-1},\"Đã đủ\")", fmt='0')
    put(th, r, 13, f"=SUM('Kết quả sau 2 tháng'!M{a}:M{b})", f_link, VND)
    put(th, r, 14, '=' + '+'.join(f"'Tính toán tháng'!V{t}" for t in ts), f_link, VND)
    put(th, r, 15, NOTE[p['key']], wrap=True); th.row_dimensions[r].height = 62; r += 1
put(th, r, 2, 'Tổng 6 người dùng', f_b)
for c in (3, 6, 8, 9, 10, 13, 14): put(th, r, c, f"=SUM({L(c)}5:{L(c)}{r-1})", f_b, VND)
put(th, r, 7, f"=IF(C{r}=0,0,F{r}/C{r})", f_b, PCT)
for c in (5, 11, 12): put(th, r, c, f"=SUM({L(c)}5:{L(c)}{r-1})", f_b, '0')
r += 2
th.cell(r, 1, 'Phát hiện chính').font = f_b; r += 1
for t in ['Dossier không bao giờ gửi khi người dùng chưa đồng ý (P3) hoặc khi ngân sách khai vượt tiền về (P2 tháng 12, P5 tháng 12).',
          'Quỹ bất ngờ rút được ngay giữa tháng mà không đụng tới tiền mục tiêu (P6).',
          'Mục tiêu đặt quá gấp so với phần dư là lý do chính khiến chậm hạn (P3, P4, P5, P6). Gợi ý cho bản sau: khi thiết lập, Dossier báo ngay "với phần dư này cần N tháng" để người dùng chỉnh thời hạn.',
          'Tiêu lố khoản linh hoạt (P1 tháng 12, P3 tháng 12) không làm giảm số đã gửi vì Dossier đề xuất gửi ngay khi tiền vào tài khoản; phần lố làm tài khoản thanh toán thiếu tiền cuối tháng (cột Chênh lệch âm), người dùng phải rút Quỹ bất ngờ hoặc cắt chi.',
          'P2 và P5 tháng 12 khai ngân sách lớn hơn tiền về: Dossier không gửi gì nhưng tháng đó vẫn thiếu tiền. Gợi ý cho bản sau: chặn bước Tiếp ở màn phân tích cho đến khi ngân sách không vượt tiền về.']:
    c = th.cell(r, 1, '• ' + t); c.font = f_n; c.alignment = Alignment(wrap_text=True, vertical='top'); th.merge_cells(start_row=r, start_column=1, end_row=r, end_column=15); th.row_dimensions[r].height = 30; r += 1
th.freeze_panes = 'C5'
for ws in wb.worksheets: ws.sheet_view.zoomScale = 90
wb.save(OUT); print('saved', OUT)
