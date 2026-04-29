# Intelligent Restaurant Management System (IRMS)

Project này triển khai một mẫu **IRMS** theo nguyên tắc **SOLID** và kiến trúc phân lớp (Clean Architecture style):

- `domain`: mô hình nghiệp vụ và interface (ports)
- `application`: use-cases/services
- `infrastructure`: adapter in-memory
- `interfaces`: entrypoint demo CLI
- `docs/architecture.md`: báo cáo kiến trúc đầy đủ (Task 1)
- `tests`: unit tests cho module cốt lõi (Task 2)

## Core module đã implement
Module được chọn: **Digital Ordering + Kitchen Workflow Coordination**

Tính năng chính:
- Tạo order với validate menu/availability/quantity
- Đẩy order vào kitchen queue với priority
- Chuyển trạng thái order theo state machine
- Phát hiện order sắp trễ deadline và phát alert

## Chạy demo
```bash
python -m irms.interfaces.demo_cli
```

## Chạy test
```bash
python -m pytest -q
```

## Cấu trúc thư mục
```text
irms/
  domain/
  application/
  infrastructure/
  interfaces/
docs/
tests/
```
