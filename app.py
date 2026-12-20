import csv  # Thư viện đọc/ghi tệp CSV
from datetime import datetime  # Xử lý và kiểm tra định dạng ngày tháng
import os  # Kiểm tra sự tồn tại của tệp dữ liệu
import streamlit as st  # Thư viện xây dựng giao diện web

TỆP_CSV = "thu_chi_ca_nhan.csv"  # Tên tệp lưu dữ liệu giao dịch bền vững
CÁC_CỘT = ["mã", "ngày", "loại", "nhóm", "số_tiền", "nội_dung"]  # Các cột chuẩn của CSV


def lưu_ra_csv(danh_sách_gd):
    """Ghi toàn bộ danh sách giao dịch xuống tệp CSV với mã hóa UTF-8 để giữ tiếng Việt."""
    with open(TỆP_CSV, mode="w", newline="", encoding="utf-8") as tệp:
        writer = csv.DictWriter(tệp, fieldnames=CÁC_CỘT)
        writer.writeheader()  # Ghi dòng tiêu đề cột
        writer.writerows(danh_sách_gd)  # Ghi từng giao dịch (mỗi phần tử là 1 dict)


def đọc_từ_csv():
    """Đọc dữ liệu từ tệp CSV và trả về list các dictionary giao dịch."""
    kết_quả = []
    if not os.path.exists(TỆP_CSV):
        return kết_quả  # Chưa có tệp (lần đầu chạy) thì trả về list rỗng, không báo lỗi

    with open(TỆP_CSV, mode="r", encoding="utf-8") as tệp:
        reader = csv.DictReader(tệp)
        for dòng in reader:
            dòng["số_tiền"] = int(dòng["số_tiền"])  # Ép kiểu số nguyên để tính toán
            kết_quả.append(dòng)
    return kết_quả


def khởi_tạo_state():
    """Khởi tạo dữ liệu trong st.session_state để giữ trạng thái qua các lần rerun của Streamlit."""
    if "danh_sach_giao_dich" not in st.session_state:
        st.session_state["danh_sach_giao_dich"] = đọc_từ_csv()
    # [MỚI] Lưu ngân sách chi tiêu tối đa theo từng tháng, dạng {"12/2026": 5000000}
    if "ngan_sach_theo_thang" not in st.session_state:
        st.session_state["ngan_sach_theo_thang"] = {}


def tạo_và_lưu_giao_dịch(danh_sách_gd, mã, ngày, loại, nhóm, số_tiền, nội_dung):
    """Kiểm tra tính hợp lệ, tạo dict giao dịch mới, thêm vào list và lưu ngay xuống CSV."""
    mã = mã.strip().upper()
    ngày = ngày.strip()
    loại = loại.strip().lower()
    nhóm = nhóm.strip().lower()
    nội_dung = nội_dung.strip()

    if not mã or not ngày or not nhóm:
        return False, "Mã, ngày và nhóm không được để trống!"

    # Giữ chuẩn lưu ngày DD/MM/YYYY cho giao dịch
    try:
        ngày = datetime.strptime(ngày, "%d/%m/%Y").strftime("%d/%m/%Y")
    except ValueError:
        return False, "Ngày phải đúng định dạng DD/MM/YYYY (VD: 20/12/2026)!"

    if loại not in ("thu", "chi"):
        return False, "Loại giao dịch chỉ được là 'thu' hoặc 'chi'!"

    if số_tiền <= 0:
        return False, "Số tiền phải lớn hơn 0!"

    # Duyệt kiểm tra trùng mã giao dịch
    for gd in danh_sách_gd:
        if gd["mã"] == mã:
            return False, f"Mã giao dịch '{mã}' đã tồn tại!"

    giao_dịch_mới = {
        "mã": mã,
        "ngày": ngày,
        "loại": loại,
        "nhóm": nhóm,
        "số_tiền": int(số_tiền),
        "nội_dung": nội_dung,
    }
    danh_sách_gd.append(giao_dịch_mới)
    lưu_ra_csv(danh_sách_gd)  # Lưu ngay xuống CSV
    return True, f"Đã thêm và lưu giao dịch '{mã}' thành công!"


def xóa_giao_dịch_theo_mã(danh_sách_gd, mã):
    """Xóa giao dịch theo mã và cập nhật lại tệp CSV."""
    mã = mã.strip().upper()
    for i, gd in enumerate(danh_sách_gd):
        if gd["mã"] == mã:
            danh_sách_gd.pop(i)
            lưu_ra_csv(danh_sách_gd)
            return True, f"Đã xóa giao dịch '{mã}'."
    return False, f"Không tìm thấy giao dịch mã '{mã}'."


def lọc_tìm_kiếm_tuần_tự(danh_sách_gd, từ_khóa):
    """Tìm kiếm tuần tự theo mã, ngày, nhóm hoặc nội dung."""
    từ_khóa = từ_khóa.strip().lower()
    if not từ_khóa:
        return list(danh_sách_gd)

    kết_quả = []
    for gd in danh_sách_gd:
        if (
            từ_khóa in gd["mã"].lower()
            or từ_khóa in gd["ngày"].lower()
            or từ_khóa in gd["nhóm"].lower()
            or từ_khóa in gd["nội_dung"].lower()
        ):
            kết_quả.append(gd)
    return kết_quả


def sắp_xếp(danh_sách_gd, tiêu_chí, giảm_dần=False):
    """Sắp xếp danh sách giao dịch theo 'ngày' hoặc 'số_tiền' và lưu thứ tự mới vào CSV."""
    if tiêu_chí == "ngày":
        danh_sách_gd.sort(
            key=lambda gd: datetime.strptime(gd["ngày"], "%d/%m/%Y"),
            reverse=giảm_dần,
        )
    else:
        danh_sách_gd.sort(key=lambda gd: gd[tiêu_chí], reverse=giảm_dần)
    lưu_ra_csv(danh_sách_gd)


def tính_thống_kê(danh_sách_gd):
    """Tính tổng thu, tổng chi, số dư và dictionary tổng hợp chi theo từng nhóm."""
    tổng_thu = 0
    tổng_chi = 0
    chi_theo_nhóm = {}

    for gd in danh_sách_gd:
        if gd["loại"] == "thu":
            tổng_thu += gd["số_tiền"]
        elif gd["loại"] == "chi":
            tổng_chi += gd["số_tiền"]
            nhóm = gd["nhóm"]
            chi_theo_nhóm[nhóm] = chi_theo_nhóm.get(nhóm, 0) + gd["số_tiền"]

    số_dư = tổng_thu - tổng_chi
    return tổng_thu, tổng_chi, số_dư, chi_theo_nhóm


# ==========================================================
# [MỚI] HỖ TRỢ TÍNH NGÂN SÁCH & THỐNG KÊ THEO THÁNG (MM/YYYY)
# ==========================================================
def lấy_danh_sách_tháng(danh_sách_gd):
    """Lấy danh sách các tháng 'MM/YYYY' có giao dịch, sắp xếp theo thời gian tăng dần."""
    khoa_thang_set = set()
    for gd in danh_sách_gd:
        dt = datetime.strptime(gd["ngày"], "%d/%m/%Y")
        khoa_thang_set.add(dt.strftime("%Y-%m"))

    if not khoa_thang_set:
        return [datetime.now().strftime("%m/%Y")]

    return [
        datetime.strptime(k, "%Y-%m").strftime("%m/%Y")
        for k in sorted(khoa_thang_set)
    ]


def lọc_giao_dịch_theo_tháng(danh_sách_gd, thang_mm_yyyy):
    """Lọc các giao dịch thuộc đúng tháng 'MM/YYYY'."""
    ket_qua = []
    for gd in danh_sách_gd:
        dt = datetime.strptime(gd["ngày"], "%d/%m/%Y")
        if dt.strftime("%m/%Y") == thang_mm_yyyy:
            ket_qua.append(gd)
    return ket_qua


def tạo_dữ_liệu_so_sánh_thu_chi(danh_sách_gd):
    """
    Trả về danh sách các dòng dạng:
    [{"Tháng": "11/2026", "Thu": ..., "Chi": ...}, ...]
    để st.bar_chart vẽ các cột Thu và Chi cạnh nhau giúp phân biệt rõ ràng.
    """
    tong_hop = {}

    for gd in danh_sách_gd:
        dt = datetime.strptime(gd["ngày"], "%d/%m/%Y")
        khoa_thang = dt.strftime("%Y-%m")

        if khoa_thang not in tong_hop:
            tong_hop[khoa_thang] = {"Thu": 0, "Chi": 0}

        if gd["loại"] == "thu":
            tong_hop[khoa_thang]["Thu"] += gd["số_tiền"]
        elif gd["loại"] == "chi":
            tong_hop[khoa_thang]["Chi"] += gd["số_tiền"]

    du_lieu_bieu_do = []
    for khoa_thang in sorted(tong_hop.keys()):
        nhan_thang = datetime.strptime(khoa_thang, "%Y-%m").strftime("%m/%Y")
        du_lieu_bieu_do.append(
            {
                "Tháng": nhan_thang,
                "Thu": tong_hop[khoa_thang]["Thu"],
                "Chi": tong_hop[khoa_thang]["Chi"],
            }
        )
    return du_lieu_bieu_do


def áp_dụng_giao_diện_financial():
    """Inject CSS phong cách bảng điều khiển tài chính (clean, border sắc, màu ngữ nghĩa)."""
    st.markdown(
        """
        <style>
            :root {
                --fin-navy: #0f2942;
                --fin-slate: #475569;
                --fin-border: #dbe3ec;
                --fin-bg-card: #ffffff;
                --fin-income: #0d9488;
                --fin-expense: #dc2626;
                --fin-accent: #1d4ed8;
            }

            .block-container {
                padding-top: 1.5rem;
                padding-bottom: 2.5rem;
                max-width: 1220px;
            }

            .fin-header {
                background: linear-gradient(120deg, #0f2942 0%, #163a5f 65%, #1d4ed8 100%);
                color: #ffffff;
                padding: 1.35rem 1.6rem;
                border-radius: 12px;
                border: 1px solid rgba(255, 255, 255, 0.12);
                margin-bottom: 1.15rem;
                box-shadow: 0 8px 24px rgba(15, 41, 66, 0.12);
            }

            .fin-header-sub {
                font-size: 0.78rem;
                letter-spacing: 0.08em;
                text-transform: uppercase;
                color: #93c5fd;
                font-weight: 600;
                margin-bottom: 0.25rem;
            }

            .fin-header-title {
                font-size: 1.65rem;
                font-weight: 700;
                margin: 0;
                line-height: 1.25;
            }

            .fin-header-desc {
                margin: 0.35rem 0 0 0;
                font-size: 0.9rem;
                color: #e2e8f0;
            }

            .kpi-card {
                background: var(--fin-bg-card);
                border: 1px solid var(--fin-border);
                border-top: 4px solid var(--fin-accent);
                border-radius: 10px;
                padding: 0.95rem 1.1rem;
                box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
            }

            .kpi-card.income { border-top-color: var(--fin-income); }
            .kpi-card.expense { border-top-color: var(--fin-expense); }
            .kpi-card.balance { border-top-color: var(--fin-navy); }
            .kpi-card.count { border-top-color: #64748b; }

            .kpi-label {
                font-size: 0.76rem;
                text-transform: uppercase;
                letter-spacing: 0.05em;
                color: var(--fin-slate);
                font-weight: 600;
            }

            .kpi-value {
                font-size: 1.38rem;
                font-weight: 700;
                color: #0f172a;
                margin-top: 0.25rem;
                font-variant-numeric: tabular-nums;
            }

            .kpi-sub {
                font-size: 0.8rem;
                color: var(--fin-slate);
                margin-top: 0.25rem;
            }

            .fin-note {
                background: #f8fafc;
                border-left: 3px solid var(--fin-accent);
                border-radius: 0 8px 8px 0;
                padding: 0.65rem 0.9rem;
                color: #334155;
                font-size: 0.88rem;
                margin: 0.5rem 0 0.9rem 0;
            }

            .stTabs [data-baseweb="tab-list"] {
                gap: 0.35rem;
                border-bottom: 1px solid var(--fin-border);
                padding-bottom: 0.25rem;
            }

            .stTabs [data-baseweb="tab"] {
                border-radius: 8px 8px 0 0;
                padding: 0.55rem 0.95rem;
                font-weight: 600;
                font-size: 0.9rem;
            }

            div[data-testid="stDataFrame"] {
                border: 1px solid var(--fin-border);
                border-radius: 10px;
                overflow: hidden;
            }
        </style>
        """,
        unsafe_allow_html=True,
    )


def thẻ_kpi(nhãn, giá_trị, mô_tả, kiểu=""):
    """Render thẻ chỉ số tài chính có đường viền phân loại."""
    st.markdown(
        f"""
        <div class="kpi-card {kiểu}">
            <div class="kpi-label">{nhãn}</div>
            <div class="kpi-value">{giá_trị}</div>
            <div class="kpi-sub">{mô_tả}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def chạy_giao_diện_streamlit():
    """Hàm dựng toàn bộ giao diện web 5 tab trên Streamlit."""
    st.set_page_config(
        page_title="Personal Finance Ledger | Quản Lý Thu - Chi",
        page_icon="📊",
        layout="wide",
    )

    khởi_tạo_state()
    áp_dụng_giao_diện_financial()
    ds_gd = st.session_state["danh_sach_giao_dich"]
    ngan_sach_map = st.session_state["ngan_sach_theo_thang"]

    # Header phong cách báo cáo tài chính
    tổng_thu_hdr, tổng_chi_hdr, số_dư_hdr, _ = tính_thống_kê(ds_gd)
    tỷ_lệ_chi = (tổng_chi_hdr / tổng_thu_hdr * 100) if tổng_thu_hdr > 0 else 0.0
    st.markdown(
        f"""
        <div class="fin-header">
            <div class="fin-header-sub">Personal Cashflow Console · CSV Ledger (DD/MM/YYYY)</div>
            <h1 class="fin-header-title">Quản Lý Thu – Chi Cá Nhân</h1>
            <p class="fin-header-desc">
                Tỷ lệ Chi / Thu hiện tại: <strong>{tỷ_lệ_chi:.1f}%</strong> ·
                Dòng tiền ròng: <strong>{số_dư_hdr:,} VNĐ</strong>
            </p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    tab_tổng_quan, tab_nhập, tab_danh_sách, tab_thống_kê, tab_giới_thiệu = st.tabs(
        [
            "1. Tổng quan",
            "2. Nhập dữ liệu",
            "3. Danh sách & Tìm kiếm",
            "4. Thống kê",
            "5. Giới thiệu nhóm",
        ]
    )

    # ==========================================================
    # TAB 1: TỔNG QUAN
    # ==========================================================
    with tab_tổng_quan:
        st.subheader("Bảng điều khiển dòng tiền")
        tổng_thu, tổng_chi, số_dư, _ = tính_thống_kê(ds_gd)

        col1, col2, col3, col4 = st.columns(4)
        with col1:
            thẻ_kpi("Số giao dịch", f"{len(ds_gd)}", "Bản ghi đã lưu CSV", "count")
        with col2:
            thẻ_kpi("Tổng thu", f"{tổng_thu:,} ₫", "Dòng tiền vào", "income")
        with col3:
            thẻ_kpi("Tổng chi", f"{tổng_chi:,} ₫", "Dòng tiền ra", "expense")
        with col4:
            thẻ_kpi("Số dư ròng", f"{số_dư:,} ₫", "Thu trừ Chi", "balance")

        st.markdown("<br>", unsafe_allow_html=True)
        if tổng_thu > 0:
            tỷ_trọng_chi = min(tổng_chi / tổng_thu, 1.0)
            st.markdown(f"**Mức độ sử dụng thu nhập cho chi tiêu:** `{tổng_chi / tổng_thu * 100:.1f}%`")
            st.progress(tỷ_trọng_chi)
        else:
            st.markdown(
                '<div class="fin-note">Chưa có khoản thu để tính tỷ lệ Chi / Thu. Hãy thêm giao dịch ở tab <strong>2. Nhập dữ liệu</strong>.</div>',
                unsafe_allow_html=True,
            )

        if số_dư < 0:
            st.error(f"Dòng tiền đang âm {abs(số_dư):,} VNĐ — chi tiêu vượt tổng thu.")
        elif len(ds_gd) > 0:
            st.success("Dòng tiền đang dương / cân bằng ổn định.")

    # ==========================================================
    # TAB 2: NHẬP DỮ LIỆU
    # ==========================================================
    with tab_nhập:
        st.subheader("Ghi nhận bút toán Thu / Chi")
        st.markdown(
            '<div class="fin-note">Định dạng ngày lưu chuẩn <strong>DD/MM/YYYY</strong>, mã giao dịch tự động chuẩn hóa chữ in hoa và kiểm tra trùng mã.</div>',
            unsafe_allow_html=True,
        )

        with st.form("form_nhap_giao_dich", clear_on_submit=True):
            c_trái, c_phải = st.columns(2)

            with c_trái:
                mã_input = st.text_input("Mã giao dịch", placeholder="VD: GD01")
                ngày_input = st.text_input(
                    "Ngày (DD/MM/YYYY)",
                    value=datetime.now().strftime("%d/%m/%Y"),
                )
                loại_input = st.selectbox("Loại giao dịch", options=["chi", "thu"])

            with c_phải:
                nhóm_input = st.text_input(
                    "Nhóm",
                    value="ăn uống",
                    help="VD: ăn uống, đi lại, học tập, giải trí, lương, khác...",
                )
                số_tiền_input = st.number_input(
                    "Số tiền (VNĐ)",
                    min_value=0,
                    step=1000,
                    format="%d",
                )
                nội_dung_input = st.text_input("Nội dung", placeholder="Mô tả ngắn gọn giao dịch")

            submitted = st.form_submit_button("Lưu giao dịch", type="primary")

        if submitted:
            thành_công, thông_báo = tạo_và_lưu_giao_dịch(
                ds_gd,
                mã_input,
                ngày_input,
                loại_input,
                nhóm_input,
                int(số_tiền_input),
                nội_dung_input,
            )
            if thành_công:
                st.success(thông_báo)
                st.rerun()
            else:
                st.warning(thông_báo)

    # ==========================================================
    # TAB 3: DANH SÁCH & TÌM KIẾM
    # ==========================================================
    with tab_danh_sách:
        st.subheader("Sổ cái giao dịch, tìm kiếm & sắp xếp")

        col_tim, col_sap_xep = st.columns([2, 2])
        with col_tim:
            từ_khóa = st.text_input(
                "Tìm kiếm tuần tự",
                placeholder="Nhập mã, ngày (DD/MM/YYYY), nhóm hoặc nội dung...",
            )

        with col_sap_xep:
            tùy_chọn_xếp = st.selectbox(
                "Sắp xếp giao dịch",
                options=[
                    "Giữ nguyên thứ tự hiện tại",
                    "Ngày: cũ đến mới",
                    "Ngày: mới đến cũ",
                    "Số tiền: thấp đến cao",
                    "Số tiền: cao đến thấp",
                ],
            )
            if st.button("Áp dụng sắp xếp"):
                if tùy_chọn_xếp == "Ngày: cũ đến mới":
                    sắp_xếp(ds_gd, "ngày", giảm_dần=False)
                elif tùy_chọn_xếp == "Ngày: mới đến cũ":
                    sắp_xếp(ds_gd, "ngày", giảm_dần=True)
                elif tùy_chọn_xếp == "Số tiền: thấp đến cao":
                    sắp_xếp(ds_gd, "số_tiền", giảm_dần=False)
                elif tùy_chọn_xếp == "Số tiền: cao đến thấp":
                    sắp_xếp(ds_gd, "số_tiền", giảm_dần=True)
                st.rerun()

        danh_sách_hiển_thị = lọc_tìm_kiếm_tuần_tự(ds_gd, từ_khóa)
        thu_loc = sum(gd["số_tiền"] for gd in danh_sách_hiển_thị if gd["loại"] == "thu")
        chi_loc = sum(gd["số_tiền"] for gd in danh_sách_hiển_thị if gd["loại"] == "chi")

        st.markdown(
            f'<div class="fin-note">Hiển thị <strong>{len(danh_sách_hiển_thị)}</strong> / {len(ds_gd)} giao dịch · '
            f'Thu (lọc): <strong>{thu_loc:,} ₫</strong> · Chi (lọc): <strong>{chi_loc:,} ₫</strong></div>',
            unsafe_allow_html=True,
        )

        if danh_sách_hiển_thị:
            bảng_hiển_thị = [
                {
                    "Mã": gd["mã"],
                    "Ngày": gd["ngày"],
                    "Loại": "🟢 THU" if gd["loại"] == "thu" else "🔴 CHI",
                    "Nhóm": gd["nhóm"],
                    "Số tiền (VNĐ)": f"{gd['số_tiền']:,}",
                    "Nội dung": gd["nội_dung"],
                }
                for gd in danh_sách_hiển_thị
            ]
            st.dataframe(bảng_hiển_thị, use_container_width=True, hide_index=True)
        else:
            st.info("Không có giao dịch nào phù hợp hoặc danh sách đang trống.")

        st.divider()
        st.markdown("**Xóa giao dịch theo mã**")
        if ds_gd:
            danh_sách_mã = [gd["mã"] for gd in ds_gd]
            c_xoa_chon, c_xoa_nut = st.columns([2, 1])
            with c_xoa_chon:
                mã_xóa = st.selectbox("Chọn mã giao dịch cần xóa", options=danh_sách_mã)
            with c_xoa_nut:
                st.write("")
                st.write("")
                if st.button("Xóa giao dịch đã chọn", type="secondary"):
                    ok, msg = xóa_giao_dịch_theo_mã(ds_gd, mã_xóa)
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.warning(msg)
        else:
            st.caption("Chưa có giao dịch nào để xóa.")

    # ==========================================================
    # TAB 4: THỐNG KÊ (NGÂN SÁCH TÍNH THEO THÁNG)
    # ==========================================================
    with tab_thống_kê:
        st.subheader("Phân tích ngân sách theo tháng & so sánh Thu – Chi")

        danh_sach_thang = lấy_danh_sách_tháng(ds_gd)
        thang_hien_tai = datetime.now().strftime("%m/%Y")
        index_mac_dinh = (
            danh_sach_thang.index(thang_hien_tai)
            if thang_hien_tai in danh_sach_thang
            else len(danh_sach_thang) - 1
        )

        # [MỚI] Chọn tháng để đặt ngân sách và kiểm tra chi tiêu tháng đó
        col_chon_thang, col_ns_thang = st.columns([1, 2])
        with col_chon_thang:
            thang_chon = st.selectbox(
                "Chọn tháng (MM/YYYY)",
                options=danh_sach_thang,
                index=index_mac_dinh,
            )

        ns_mac_dinh = int(ngan_sach_map.get(thang_chon, 0))
        with col_ns_thang:
            ngan_sach_thang = st.number_input(
                f"Ngân sách chi tiêu tối đa tháng {thang_chon} (VNĐ) — nhập 0 để bỏ qua",
                min_value=0,
                value=ns_mac_dinh,
                step=100000,
                format="%d",
                key=f"ns_input_{thang_chon}",
            )
            ngan_sach_map[thang_chon] = int(ngan_sach_thang)

        gd_thang = lọc_giao_dịch_theo_tháng(ds_gd, thang_chon)
        thu_thang, chi_thang, du_thang, chi_theo_nhom_thang = tính_thống_kê(gd_thang)

        c_t1, c_t2, c_t3 = st.columns(3)
        c_t1.metric(f"Thu tháng {thang_chon}", f"{thu_thang:,} VNĐ")
        c_t2.metric(f"Chi tháng {thang_chon}", f"{chi_thang:,} VNĐ")
        c_t3.metric(f"Số dư tháng {thang_chon}", f"{du_thang:,} VNĐ")

        if ngan_sach_thang > 0:
            ty_le_ns = chi_thang / ngan_sach_thang
            st.progress(min(ty_le_ns, 1.0))
            if chi_thang > ngan_sach_thang:
                st.error(
                    f"CẢNH BÁO: Chi tháng {thang_chon} ({chi_thang:,} VNĐ) đã vượt ngân sách "
                    f"{chi_thang - ngan_sach_thang:,} VNĐ ({ty_le_ns * 100:.1f}%)."
                )
            else:
                st.success(
                    f"Trong ngân sách tháng {thang_chon}: Còn dư {ngan_sach_thang - chi_thang:,} VNĐ "
                    f"({ty_le_ns * 100:.1f}% / {ngan_sach_thang:,} VNĐ)."
                )
        else:
            st.info(f"Nhập mức ngân sách lớn hơn 0 để kiểm tra cảnh báo vượt chi cho tháng {thang_chon}.")

        st.divider()
        st.subheader("Biểu đồ cột phân biệt Thu và Chi")

        du_lieu_so_sanh = tạo_dữ_liệu_so_sánh_thu_chi(ds_gd)
        if du_lieu_so_sanh:
            st.markdown("**So sánh Thu và Chi theo tháng (VNĐ)**")
            st.bar_chart(
                du_lieu_so_sanh,
                x="Tháng",
                y=["Thu", "Chi"],
                stack=False,
            )

            tổng_thu_all, tổng_chi_all, _, _ = tính_thống_kê(ds_gd)
            st.markdown("**Tổng quan so sánh tổng Thu và tổng Chi toàn bộ (VNĐ)**")
            st.bar_chart(
                [
                    {"Loại": "Tổng Thu", "Số tiền (VNĐ)": tổng_thu_all},
                    {"Loại": "Tổng Chi", "Số tiền (VNĐ)": tổng_chi_all},
                ],
                x="Loại",
                y="Số tiền (VNĐ)",
            )
        else:
            st.info("Chưa có giao dịch nào để vẽ biểu đồ phân biệt Thu và Chi.")

        st.divider()
        st.markdown(f"**Bảng tổng hợp chi tiêu theo nhóm — Tháng {thang_chon}**")
        if chi_theo_nhom_thang:
            bảng_nhóm = [
                {"Nhóm chi tiêu": nhóm, "Tổng chi (VNĐ)": f"{tiền:,}"}
                for nhóm, tiền in chi_theo_nhom_thang.items()
            ]
            st.dataframe(bảng_nhóm, use_container_width=True, hide_index=True)

            biểu_đồ_data = {nhóm: tiền for nhóm, tiền in chi_theo_nhom_thang.items()}
            st.bar_chart(biểu_đồ_data)
        else:
            st.info(f"Chưa có khoản chi nào trong tháng {thang_chon} để thống kê theo nhóm.")

    # ==========================================================
    # TAB 5: GIỚI THIỆU NHÓM
    # ==========================================================
    with tab_giới_thiệu:
        st.subheader("ĐỒ ÁN: CẤU TRÚC DỮ LIỆU TÀI CHÍNH VÀ GIẢI THUẬT")
        st.markdown(
            """
            **Đề tài 1: Xây dựng chương trình quản lý thu – chi cá nhân**

            **Cấu trúc dữ liệu & Giải thuật áp dụng:**
            * Dùng `list` lưu danh sách giao dịch; mỗi giao dịch là một `dictionary`.
            * Dùng `dictionary` tổng hợp số tiền chi theo từng nhóm.
            * Tìm kiếm tuần tự theo mã, ngày, nhóm hoặc nội dung.
            * Sắp xếp giao dịch theo ngày hoặc số tiền.
            * Đọc/ghi tệp CSV (`UTF-8`) để lưu trữ dữ liệu bền vững.

            **Thành viên nhóm:**
            * Trần Minh Khôi
            * Huỳnh Gia Khánh
            * Nguyễn Đức Đạt
            * Nguyễn Khang
            * Phạm Quốc Đạt
            """
        )


if __name__ == "__main__":
    chạy_giao_diện_streamlit()