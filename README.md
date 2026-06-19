# Monitoring Stack: Prometheus + Grafana

Dự án giám sát hệ thống sử dụng **Prometheus** để thu thập metrics và **Grafana** để trực quan hóa dữ liệu.

## Kiến trúc

```
┌─────────────────────────────────────────────────────────────┐
│                     Docker Network                           │
│                                                             │
│  ┌──────────┐    ┌─────────────┐    ┌──────────────────┐   │
│  │  Grafana │◄───│  Prometheus │◄───│  Node Exporter   │   │
│  │  :3000   │    │    :9090    │    │     :9100        │   │
│  └──────────┘    └──────┬──────┘    └──────────────────┘   │
│                         │                                   │
│                         ├───────────┌──────────────────┐   │
│                         │           │    cAdvisor      │   │
│                         │           │     :8080        │   │
│                         │           └──────────────────┘   │
│                         │                                   │
│                         ├───────────┌──────────────────┐   │
│                         │           │   Sample App     │   │
│                         │           │     :8000        │   │
│                         │           └──────────────────┘   │
│                         │                                   │
│  ┌──────────────┐       │                                   │
│  │ Alertmanager │◄──────┘                                   │
│  │    :9093     │                                           │
│  └──────────────┘                                           │
└─────────────────────────────────────────────────────────────┘
```

## Thành phần

| Service | Port | Mô tả |
|---------|------|--------|
| **Prometheus** | 9090 | Thu thập và lưu trữ metrics |
| **Grafana** | 3000 | Dashboard trực quan hóa |
| **Node Exporter** | 9100 | Metrics hệ thống (CPU, RAM, Disk, Network) |
| **cAdvisor** | 8080 | Metrics Docker containers |
| **Alertmanager** | 9093 | Quản lý và gửi cảnh báo |
| **Sample App** | 8000 | Ứng dụng Python mẫu với metrics |

## Yêu cầu

- Docker & Docker Compose
- Tối thiểu 2GB RAM

## Khởi chạy

```bash
# Khởi chạy toàn bộ stack
docker compose up -d

# Xem logs
docker compose logs -f

# Dừng stack
docker compose down

# Dừng và xóa toàn bộ dữ liệu
docker compose down -v
```

## Truy cập

- **Grafana**: http://localhost:3000 (user: `admin`, password: `admin`)
- **Prometheus**: http://localhost:9090
- **Alertmanager**: http://localhost:9093
- **Sample App**: http://localhost:8000
- **Sample App Metrics**: http://localhost:8000/metrics

## Cấu trúc thư mục

```
monitoring/
├── docker-compose.yml          # Orchestration
├── .env                        # Environment variables
├── .gitignore
├── prometheus/
│   ├── prometheus.yml          # Prometheus config
│   └── alert.rules.yml        # Alert rules
├── grafana/
│   ├── provisioning/
│   │   ├── datasources/
│   │   │   └── datasource.yml # Auto-provision Prometheus datasource
│   │   └── dashboards/
│   │       └── dashboard.yml  # Dashboard provisioning config
│   └── dashboards/
│       └── system-monitoring.json  # Pre-built dashboard
├── alertmanager/
│   └── alertmanager.yml        # Alertmanager config
└── sample-app/
    ├── app.py                  # Flask app với Prometheus metrics
    ├── requirements.txt
    └── Dockerfile
```

## Tùy chỉnh

### Thêm target mới vào Prometheus

Chỉnh sửa `prometheus/prometheus.yml`, thêm job mới:

```yaml
- job_name: "my-new-service"
  static_configs:
    - targets: ["service-host:port"]
```

Sau đó reload config:
```bash
curl -X POST http://localhost:9090/-/reload
```

### Cấu hình cảnh báo qua Slack/Email

Chỉnh sửa `alertmanager/alertmanager.yml` và bỏ comment phần receiver tương ứng.

### Thêm dashboard Grafana

1. Tạo dashboard trên Grafana UI
2. Export JSON và lưu vào `grafana/dashboards/`
3. Restart Grafana: `docker compose restart grafana`

## Metrics mẫu từ Sample App

Ứng dụng mẫu cung cấp các endpoint:

| Endpoint | Mô tả |
|----------|--------|
| `GET /` | Trang chủ |
| `GET /api/data` | Trả về dữ liệu mẫu (response time 10-300ms) |
| `GET /api/slow` | Endpoint chậm (response time 500ms-2s) |
| `GET /api/error` | Endpoint có 30% tỉ lệ lỗi 500 |
| `GET /health` | Health check |
| `GET /metrics` | Prometheus metrics endpoint |

## Gợi ý Dashboard từ Grafana.com

Bạn có thể import thêm dashboard từ [Grafana Dashboards](https://grafana.com/grafana/dashboards/):

- **Node Exporter Full**: ID `1860`
- **Docker Monitoring**: ID `893`
- **Prometheus Stats**: ID `2`
