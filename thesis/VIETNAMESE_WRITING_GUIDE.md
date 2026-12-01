# Hướng dẫn Viết Luận văn Tiếng Việt - Quick Reference

## Thuật ngữ chuyên ngành (English → Vietnamese)

### Core concepts
| English | Vietnamese | Viết tắt |
|---------|------------|----------|
| Log Anomaly Detection | Phát hiện bất thường trên log | LogAD |
| Machine Learning | Học máy | ML |
| Deep Learning | Học sâu | DL |
| Large Language Model | Mô hình ngôn ngữ lớn | LLM |
| Classical Machine Learning | Học máy cổ điển | Classical ML |
| Feature Engineering | Trích xuất đặc trưng | - |
| Hyperparameter Tuning | Điều chỉnh siêu tham số | - |

### Methods & Models
| English | Vietnamese |
|---------|------------|
| K-Nearest Neighbors | K láng giềng gần nhất |
| Decision Tree | Cây quyết định |
| Neural Network | Mạng nơ-ron |
| Transformer | Transformer (giữ nguyên) |
| Retrieval Augmented Generation | Sinh tăng cường truy xuất |
| Sentence Embedding | Embedding câu / Vector hóa câu |

### Metrics
| English | Vietnamese |
|---------|------------|
| Precision | Độ chính xác |
| Recall | Độ phủ / Độ nhạy |
| F1-Score | Điểm F1 |
| False Positive | Dương tính giả |
| False Negative | Âm tính giả |
| True Positive | Dương tính thật |
| True Negative | Âm tính thật |

### Experimental terms
| English | Vietnamese |
|---------|------------|
| Training set | Tập huấn luyện |
| Validation set | Tập kiểm định |
| Test set | Tập kiểm tra |
| Benchmark | Đánh giá chuẩn |
| Baseline | Phương pháp cơ sở |
| State-of-the-art | Hiện đại nhất / Tiên tiến nhất |
| Reproducibility | Khả năng tái tạo |

---

## Cấu trúc câu học thuật

### Giới thiệu vấn đề
```
✓ Luận văn này nghiên cứu...
✓ Chúng tôi tập trung vào...
✓ Mục tiêu của nghiên cứu là...
✓ Vấn đề đặt ra là...
```

### Trình bày phương pháp
```
✓ Chúng tôi đề xuất...
✓ Phương pháp được chia thành X bước...
✓ Đầu tiên, chúng tôi...
✓ Tiếp theo, chúng tôi thực hiện...
✓ Cuối cùng, chúng tôi đánh giá...
```

### So sánh và phân tích
```
✓ So với [method A], [method B] có...
✓ Khác với nghiên cứu trước, chúng tôi...
✓ Kết quả cho thấy...
✓ Điều này chứng tỏ...
✓ Từ đó có thể thấy...
```

### Kết luận
```
✓ Kết quả cho thấy rằng...
✓ Nghiên cứu này đóng góp...
✓ Hướng nghiên cứu tiếp theo...
✓ Hạn chế của nghiên cứu là...
```

---

## Quy ước viết số và đơn vị

### Số lượng
```
✓ 575.061 blocks (dùng dấu chấm cho phần nghìn)
✓ 2,93% (dùng dấu phẩy cho phần thập phân)
✓ 11 MB (khoảng cách giữa số và đơn vị)
```

### Thời gian
```
✓ 20 giây
✓ 10 phút
✓ 2 giờ
```

### Tỷ lệ
```
✓ 80/10/10 (train/validation/test)
✓ 70/15/15
```

---

## LaTeX Commands cho tiếng Việt

### Trích dẫn
```latex
% Trong câu
Theo nghiên cứu của Yu và cộng sự \cite{yu2024lightad}, ...

% Cuối câu
...như đã trình bày trong \cite{yu2024lightad}.

% Nhiều citation
\cite{yu2024lightad,gu2024logformer,jiang2024lograg}
```

### Nhấn mạnh
```latex
% Italic (thuật ngữ tiếng Anh)
\textit{deep learning}

% Bold (định nghĩa quan trọng)
\textbf{Định nghĩa 1:} Log anomaly detection là...

% Code/command
\texttt{hdfs\_split\_unified.npz}
```

### Danh sách
```latex
% Bullet list
\begin{itemize}
    \item Điểm thứ nhất
    \item Điểm thứ hai
\end{itemize}

% Numbered list
\begin{enumerate}
    \item Bước 1: ...
    \item Bước 2: ...
\end{enumerate}
```

### Công thức toán học
```latex
% Inline
Precision được tính bằng công thức $P = \frac{TP}{TP + FP}$

% Display
\[
F1 = \frac{2 \cdot P \cdot R}{P + R}
\]
```

---

## Mẫu viết các phần thường dùng

### Abstract (Tóm tắt)
```latex
\begin{abstract}
Luận văn này thực hiện đánh giá thực nghiệm ba phương pháp phát hiện 
bất thường trên log đại diện cho ba thế hệ học máy: Classical ML 
(LightAD), Deep Learning (LogFormer), và LLM (LogRAG). Để đảm bảo 
so sánh công bằng, chúng tôi đề xuất giao thức tiền xử lý thống nhất 
(unified preprocessing protocol) với 4 giai đoạn, trong đó 3 giai đoạn 
đầu được chia sẻ cho tất cả phương pháp để đảm bảo cùng test set. 
Kết quả thực nghiệm trên hai datasets HDFS và BGL cho thấy...

\textbf{Từ khóa:} phát hiện bất thường, log analysis, so sánh thực nghiệm, 
học máy, học sâu, mô hình ngôn ngữ lớn
\end{abstract}
```

### Section: Động lực nghiên cứu
```latex
\section{Động lực nghiên cứu}
\label{sec:motivation}

Hệ thống phần mềm hiện đại tạo ra hàng triệu dòng log mỗi ngày. 
Phân tích thủ công log để phát hiện sự cố là không khả thi, do đó 
các phương pháp tự động hóa dựa trên machine learning được phát triển. 
Tuy nhiên, với sự xuất hiện liên tiếp của deep learning và LLM-based 
methods, một câu hỏi đặt ra là: \textit{Phương pháp nào thực sự tốt 
nhất cho log anomaly detection trong thực tế?}

Các nghiên cứu trước đây thường chỉ so sánh một thế hệ methods 
(ví dụ: classical ML với classical ML, hoặc deep learning với deep learning). 
Chưa có nghiên cứu nào so sánh hệ thống ba thế hệ trên cùng datasets 
với cùng evaluation protocol. Điều này tạo ra \textbf{research gap} 
mà luận văn này hướng tới giải quyết.
```

### Section: Đóng góp
```latex
\section{Đóng góp của luận văn}
\label{sec:contributions}

Luận văn này có các đóng góp chính như sau:

\begin{enumerate}
    \item \textbf{Unified preprocessing protocol:} Đề xuất giao thức 
          tiền xử lý thống nhất với 4 giai đoạn, đảm bảo so sánh công 
          bằng giữa các phương pháp khác nhau.
    
    \item \textbf{Cross-generational comparison:} So sánh hệ thống ba 
          thế hệ machine learning (Classical ML, Deep Learning, LLM) 
          trên cùng datasets và test set.
    
    \item \textbf{Multi-dimensional evaluation:} Đánh giá không chỉ 
          accuracy mà còn computational cost, explainability, và 
          error patterns.
    
    \item \textbf{Practical guidelines:} Cung cấp decision tree để 
          lựa chọn phương pháp phù hợp dựa trên deployment constraints.
    
    \item \textbf{Reusable artifacts:} Công khai datasets splits, 
          preprocessing scripts, và implementation code để hỗ trợ 
          nghiên cứu tương lai.
\end{enumerate}
```

---

## Checklist trước khi nộp

### Nội dung
- [ ] Tất cả thuật ngữ tiếng Anh được giải thích tiếng Việt lần đầu xuất hiện
- [ ] Các con số nhất quán giữa các chapter
- [ ] Tất cả hình vẽ và bảng biểu có caption tiếng Việt
- [ ] Cross-references hoạt động đúng
- [ ] Citations đầy đủ và đúng format

### Format
- [ ] Font size: 12pt
- [ ] Line spacing: 1.5
- [ ] Margins: top=2.5cm, bottom=2.5cm, left=3cm, right=2cm
- [ ] Page numbers ở giữa footer
- [ ] Headers đúng theo quy định trường

### LaTeX
- [ ] Compile thành công không có error
- [ ] Warnings đã được xử lý
- [ ] PDF đầu ra đọc được trên mọi thiết bị
- [ ] Bookmarks (mục lục PDF) hiển thị đúng

---

## Useful LaTeX snippets

### Algorithm block
```latex
\begin{algorithm}[htbp]
\caption{Unified Preprocessing Pipeline}
\label{alg:preprocessing}
\begin{algorithmic}[1]
\REQUIRE Raw logs $L$, labels $Y$
\ENSURE Train/val/test splits
\STATE Parse logs using Drain → templates $T$
\STATE Group by SessionId → sessions $S$
\STATE Split $S$ into train/val/test with seed=42
\RETURN train\_sessions, val\_sessions, test\_sessions
\end{algorithmic}
\end{algorithm}
```

### Two-column table
```latex
\begin{table}[htbp]
\centering
\caption{Thống kê datasets}
\label{tab:dataset-stats}
\begin{tabular}{lcc}
\toprule
\textbf{Đặc điểm} & \textbf{HDFS} & \textbf{BGL} \\
\midrule
Tổng sessions & 575.061 & 61.846 \\
Tỷ lệ anomaly & 2,93\% & 10,23\% \\
Vocabulary size & 29 & 267.886 \\
\bottomrule
\end{tabular}
\end{table}
```

### Side-by-side figures
```latex
\begin{figure}[htbp]
\centering
\begin{subfigure}{0.48\textwidth}
    \includegraphics[width=\textwidth]{fig1.pdf}
    \caption{HDFS results}
    \label{fig:hdfs-results}
\end{subfigure}
\hfill
\begin{subfigure}{0.48\textwidth}
    \includegraphics[width=\textwidth]{fig2.pdf}
    \caption{BGL results}
    \label{fig:bgl-results}
\end{subfigure}
\caption{Kết quả trên hai datasets}
\label{fig:results}
\end{figure}
```

---

**Lưu ý:** Luôn tham khảo quy định cụ thể của trường về format luận văn!
