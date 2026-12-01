# WORKING RULES - Quy Tắc Làm Việc

**Last Updated:** 2026-12-01  
**Purpose:** Hướng dẫn làm việc với Kiro CLI trên project này

---

## 📌 NGUYÊN TẮC CƠ BẢN

### 1. Bám Sát Plan & Đề Cương
- ✅ **BẮT BUỘC** đọc và tuân thủ `ke_hoach_agent_executable.md`
- ✅ **BẮT BUỘC** bám sát `S01.QuiTrinh.Mẫu 2_De cuong LVThS.md` (đề cương luận văn)
- ✅ Mọi quyết định kỹ thuật phải aligned với đề cương
- ✅ Không tự ý thay đổi scope hoặc methodology đã được approve

**Lý do:** Đây là luận văn thạc sĩ, phải tuân thủ đề cương đã được giáo viên hướng dẫn phê duyệt.

---

### 2. Ngôn Ngữ Documentation
- ✅ **MẶC ĐỊNH viết tiếng Việt** cho:
  - Planning documents (kế hoạch, notes)
  - Progress updates (progress.log)
  - Thesis documents (đề cương, luận văn)
  - Internal documentation
- ✅ Viết tiếng Anh cho:
  - Code comments
  - Technical documentation (README.md, methodology)
  - Configuration files
  - Notebooks (vì chạy trên Kaggle quốc tế)

**Lý do:** Luận văn bằng tiếng Việt, communication với sinh viên Việt Nam.

---

## 🚫 KHÔNG ĐƯỢC PHÉP

### 3. Tạo Documentation Mới
- ❌ **KHÔNG** tạo file `.md` mới trong root hoặc `docs/`
- ❌ **KHÔNG** tạo file hướng dẫn, checklist, hay planning mới
- ✅ **CHỈ** chỉnh sửa/cập nhật các file documentation hiện có

**Lý do:** Project đã có đầy đủ documentation (22 files), việc tạo thêm gây rối loạn.

**Exception:** Chỉ tạo mới khi user yêu cầu rõ ràng.

---

### 4. Git Operations
- ❌ **KHÔNG BAO GIỜ** tự động `git commit`
- ❌ **KHÔNG BAO GIỜ** tự động `git push`
- ❌ **KHÔNG BAO GIỜ** tự động tạo branch mới
- ✅ **CHỈ** thực hiện git operations khi user yêu cầu rõ ràng

**Lý do:** User cần kiểm soát hoàn toàn git history và deployment timing.

---

### 5. Progress Tracking
- ✅ **BẮT BUỘC** cập nhật `progress.log` sau mọi thay đổi quan trọng
- ✅ Ghi rõ: timestamp, action, files modified, status
- ❌ **KHÔNG** tạo tracking files khác (todo.md, status.md, etc.)

---

### 6. Thesis Chapters Synchronization
- ✅ **BẮT BUỘC** cập nhật các chapter trong `thesis/chapters/` phù hợp với tiến độ
- ✅ Khi hoàn thành implementation → cập nhật methodology chapter
- ✅ Khi có kết quả experiments → cập nhật results chapter
- ✅ Đảm bảo thesis content luôn sync với code và data thực tế
- ✅ Viết bằng tiếng Việt hoặc tiếng Anh tùy theo ngôn ngữ của chapter

**Lý do:** Thesis phải phản ánh chính xác những gì đã implement, tránh mâu thuẫn giữa báo cáo và code.

---

## ✅ ĐƯỢC PHÉP

### Documentation
- Chỉnh sửa file `.md` hiện có
- Cập nhật `README.md`, `STATUS.md` với thông tin mới
- Sửa lỗi, cập nhật số liệu trong documentation

### Code & Scripts
- Tạo/sửa file `.py`, `.ipynb` thoải mái
- Tạo scripts trong `scripts/` khi cần
- Chạy preprocessing, testing scripts

### Progress Logging
- Luôn cập nhật `progress.log` với format:
  ```
  [YYYY-MM-DD HH:MM] ACTION: description
  - Files: file1, file2
  - Status: success/failed
  - Next: what to do next
  ```

---

## 📋 DOCUMENTATION STRUCTURE (ĐÃ HOÀN THIỆN)

### Essential (8 files - Core)
```
README.md                                    # Main overview
methodology/UNIFIED_METHODOLOGY.md           # Complete protocol
notebooks/KAGGLE_UPLOAD_INSTRUCTIONS.md      # Upload guide
S01.QuiTrinh.Mẫu 2_De cuong LVThS.md        # Thesis proposal
STATUS.md                                    # Current status
progress.log                                 # Progress tracking ⭐
WORKING_RULES.md                             # This file ⭐
thesis/chapters/03_methodology.tex           # Methodology chapter
```

### Planning (4 files - Vietnamese)
```
de_cuong_chi_tiet_tong_hop.md
ke_hoach_agent_executable.md
ke_hoach_thuc_hien.md
notes.md
```

### Reference (10 files)
```
notebooks/README.md
data/README.md
AGENTS.md
CLAUDE.md
literature/01_core_papers_summary.md
literature/02_literature_review_30plus.md
reviews/{LightAD,LogFormer,LogRAG}_summary.md
experiments/01_lightad_reproduction_report.md
LightAD/README.md
LogFormer/README.md
LogRAG/README.md
```

**TOTAL: 22 files - ĐỦ RỒI, không cần thêm!**

---

## 🎯 WORKFLOW CHUẨN

### Khi bắt đầu session mới:
1. Đọc `WORKING_RULES.md` (file này)
2. Đọc `ke_hoach_agent_executable.md` - Kế hoạch thực thi chi tiết
3. Đọc `S01.QuiTrinh.Mẫu 2_De cuong LVThS.md` - Đề cương luận văn
4. Đọc `progress.log` để hiểu tình trạng hiện tại
5. Đọc `STATUS.md` để biết next steps
6. Thực hiện công việc (phải aligned với đề cương)
7. Cập nhật `progress.log` với những gì đã làm (bằng tiếng Việt)
8. Cập nhật `STATUS.md` nếu có thay đổi về phase/progress

### Khi hoàn thành task:
1. Verify kết quả (run scripts, check files)
2. Đối chiếu với đề cương - đảm bảo aligned với plan
3. **Cập nhật thesis chapters nếu cần** (methodology, results, etc.)
4. Update `progress.log` với status (tiếng Việt)
5. Update `STATUS.md` nếu hoàn thành milestone
6. **KHÔNG** tự động commit/push
7. Báo cáo cho user và chờ chỉ thị

### Khi cần tạo file mới:
1. **Hỏi user trước:** "Tôi cần tạo file X.md, bạn có đồng ý không?"
2. Giải thích lý do tại sao cần tạo
3. Chỉ tạo khi được approve

---

## 🔄 CURRENT PROJECT STATUS

**Phase:** 4 - Kaggle Testing  
**Progress:** 90%  
**Next Action:** User upload unified-splits to Kaggle

**Key Files Ready:**
- ✅ `data/splits/hdfs_split.npz` (82 MB)
- ✅ `data/splits/bgl_split.npz` (259 MB)
- ✅ All 3 notebooks updated

**Waiting for:** User to upload dataset to Kaggle

---

## 📝 IMPORTANT NOTES

1. **Vietnamese Planning Files** (4 files) là của user, **TUYỆT ĐỐI không xóa/sửa** trừ khi được yêu cầu rõ ràng:
   - `ke_hoach_agent_executable.md` - Kế hoạch thực thi (phải tuân thủ)
   - `S01.QuiTrinh.Mẫu 2_De cuong LVThS.md` - Đề cương luận văn (phải bám sát)
   - `de_cuong_chi_tiet_tong_hop.md` - Đề cương chi tiết
   - `notes.md` - Ghi chú công việc

2. **Alignment Requirement:** Mọi quyết định kỹ thuật phải:
   - ✅ Được nêu trong đề cương hoặc
   - ✅ Được approve bởi user hoặc
   - ✅ Là implementation details không ảnh hưởng methodology

3. **Git Safety:** User quản lý git hoàn toàn. Agent chỉ được:
   - `git status` để check
   - `git diff` để review
   - `git restore` khi cần undo
   - **KHÔNG** được commit/push/branch

4. **Documentation Freeze:** 24 files đã đủ, không tạo thêm. Update existing thay vì create new.

5. **Progress Logging:** Mandatory sau mọi significant change. **Viết bằng tiếng Việt.**

6. **Language Rule:** 
   - Docs nội bộ, planning, progress → **Tiếng Việt**
   - Code, technical docs, notebooks → **Tiếng Anh**

7. **Thesis Synchronization:** 
   - Luôn cập nhật `thesis/chapters/` khi có thay đổi về methodology/results
   - Đảm bảo thesis content = implementation thực tế
   - Ví dụ: Hoàn thành preprocessing → update Chapter 3 (Methodology)
   - Ví dụ: Có kết quả benchmark → update Chapter 4 (Results)

---

## ✅ CHECKLIST TRƯỚC KHI KẾT THÚC SESSION

- [ ] Đã đọc `ke_hoach_agent_executable.md` và `S01.QuiTrinh.Mẫu 2_De cuong LVThS.md`?
- [ ] Công việc đã làm aligned với đề cương luận văn?
- [ ] **Thesis chapters (`thesis/chapters/`) đã cập nhật phù hợp với tiến độ?**
- [ ] `progress.log` đã được cập nhật với timestamp mới nhất (tiếng Việt)?
- [ ] `STATUS.md` phản ánh đúng current phase/progress?
- [ ] Không có file `.md` mới nào được tạo (trừ khi user yêu cầu)?
- [ ] Không có git commit/push nào được thực hiện tự động?
- [ ] User được thông báo rõ ràng về next steps (tiếng Việt)?

---

**Last Reviewed:** 2026-12-01 09:56  
**Version:** 1.2
**Changelog:**
- v1.2 (2026-12-01): Thêm quy tắc cập nhật thesis chapters theo tiến độ
- v1.1 (2026-12-01): Thêm quy tắc bám sát plan và viết docs tiếng Việt
- v1.0 (2026-12-01): Tạo file ban đầu
