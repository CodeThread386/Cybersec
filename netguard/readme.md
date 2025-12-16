# NetGuard Pro - Continuous Network Monitoring

Real-time network monitoring tool with security analysis and performance tracking. Pure Python, no dependencies required.

## Features

**Network Monitoring**
- HTTP/HTTPS availability and response times
- DNS resolution (IPv4/IPv6)
- Ping latency tests
- Port scanning (HTTP, HTTPS, FTP, SSH)

**Security Analysis**
- SSL/TLS certificate validation and expiry tracking
- Security headers verification (HSTS, CSP, X-Frame-Options, etc.)
- Overall security score (0-100%)
- Automatic incident detection (CRITICAL → LOW)

**Performance Stats**
- Uptime percentage tracking
- Average/Min/Max response times
- Historical analysis (last 50 checks)

## Quick Start

```bash
# Basic usage (prompts for URL and interval)
python netguard_monitor.py

# Monitor with command line arguments
python netguard_monitor.py google.com 30

# Quick checks every 10 seconds
python netguard_monitor.py github.com 10
```

**Requirements:** Python 3.6+ (no external packages needed)

## Example Output

```
🛡️  NetGuard Pro - Continuous Network Monitoring System

Target: https://google.com
Monitoring Since: 2025-12-16 14:30:00
Total Checks: 25

🌐 Overall Status
  Status: ONLINE
  Response Time: 145.23ms
  Ping Time: 12.45ms

🔐 SSL/TLS Certificate
  Status: ✓ Valid
  Protocol: TLSv1.3
  Expires: 2025-03-15 (89 days)

🌐 DNS Information
  IPv4: 142.250.80.46, 142.250.80.78
  IPv6: 2607:f8b0:4004:c07::71

🛡️ Security Analysis
  Security Score: 83%
  ✓ Strict-Transport-Security
  ✓ Content-Security-Policy
  ✗ Permissions-Policy

📊 Performance Statistics
  Uptime: 100.00% (25/25 checks)
  Avg Response: 152.34ms
```

## Incident Severity Levels

- **CRITICAL** - Website down/unreachable
- **HIGH** - DNS failures, SSL errors
- **MEDIUM** - SSL expiring (<30 days), slow responses (>5s)
- **LOW** - Poor security score, missing headers

## Color Coding

- 🟢 Green - Good/Healthy
- 🟡 Yellow - Warning
- 🔴 Red - Critical/Error
- ⚪ Gray - Info/Neutral

## Stop Monitoring

Press `Ctrl+C` for session summary with uptime stats and incident count.

---

**NetGuard Pro v1.0** - Professional network monitoring for security and reliability.