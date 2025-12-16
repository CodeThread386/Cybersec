#!/usr/bin/env python3
"""
NetGuard Pro - Continuous Network Monitoring System
A professional network monitoring tool with real-time status updates
Uses only Python standard library - no external dependencies required
"""

import socket
import ssl
import time
import json
import subprocess
import platform
from datetime import datetime
from urllib.parse import urlparse
from urllib.request import urlopen, Request
from urllib.error import URLError, HTTPError
from collections import deque
from statistics import mean
import sys

class Colors:
    """ANSI color codes for terminal output"""
    HEADER = '\033[95m'
    OKBLUE = '\033[94m'
    OKCYAN = '\033[96m'
    OKGREEN = '\033[92m'
    WARNING = '\033[93m'
    FAIL = '\033[91m'
    ENDC = '\033[0m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    GRAY = '\033[90m'

class NetworkMonitor:
    def __init__(self, target_url, check_interval=30):
        self.target_url = target_url if target_url.startswith('http') else f'https://{target_url}'
        self.parsed_url = urlparse(self.target_url)
        self.hostname = self.parsed_url.hostname
        self.check_interval = check_interval
        self.history = deque(maxlen=50)  # Store last 50 checks
        self.incident_log = []
        self.start_time = datetime.now()
        self.check_count = 0
        
    def clear_screen(self):
        """Clear terminal screen"""
        subprocess.run('clear' if platform.system() != 'Windows' else 'cls', shell=True)
    
    def print_header(self):
        """Print monitoring dashboard header"""
        print(f"\n{Colors.OKCYAN}{'='*80}{Colors.ENDC}")
        print(f"{Colors.BOLD}{Colors.OKGREEN}🛡️  NetGuard Pro - Continuous Network Monitoring System{Colors.ENDC}")
        print(f"{Colors.OKCYAN}{'='*80}{Colors.ENDC}\n")
        
    def print_section(self, title):
        """Print section header"""
        print(f"\n{Colors.BOLD}{Colors.OKBLUE}{title}{Colors.ENDC}")
        print(f"{Colors.GRAY}{'─'*80}{Colors.ENDC}")
    
    def resolve_dns(self):
        """Resolve hostname to IP addresses"""
        try:
            # Get IPv4 address
            ipv4_list = []
            try:
                addr_info = socket.getaddrinfo(self.hostname, None, socket.AF_INET)
                ipv4_list = list(set([addr[4][0] for addr in addr_info]))
            except:
                pass
            
            # Get IPv6 address
            ipv6_list = []
            try:
                addr_info = socket.getaddrinfo(self.hostname, None, socket.AF_INET6)
                ipv6_list = list(set([addr[4][0] for addr in addr_info]))
            except:
                pass
            
            if ipv4_list or ipv6_list:
                return {
                    'success': True,
                    'ipv4': ipv4_list,
                    'ipv6': ipv6_list
                }
            else:
                return {
                    'success': False,
                    'error': 'No IP addresses found',
                    'ipv4': [],
                    'ipv6': []
                }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'ipv4': [],
                'ipv6': []
            }
    
    def check_ssl(self):
        """Check SSL/TLS certificate"""
        if not self.target_url.startswith('https'):
            return {
                'success': False,
                'enabled': False,
                'message': 'HTTPS not enabled'
            }
        
        try:
            context = ssl.create_default_context()
            port = self.parsed_url.port or 443
            
            with socket.create_connection((self.hostname, port), timeout=10) as sock:
                with context.wrap_socket(sock, server_hostname=self.hostname) as ssock:
                    cert = ssock.getpeercert()
                    
                    # Extract certificate info
                    not_after = datetime.strptime(cert['notAfter'], '%b %d %H:%M:%S %Y %Z')
                    days_until_expiry = (not_after - datetime.now()).days
                    
                    return {
                        'success': True,
                        'enabled': True,
                        'version': ssock.version(),
                        'cipher': ssock.cipher()[0],
                        'issuer': dict(x[0] for x in cert['issuer']),
                        'subject': dict(x[0] for x in cert['subject']),
                        'expires': not_after.strftime('%Y-%m-%d'),
                        'days_until_expiry': days_until_expiry
                    }
        except Exception as e:
            return {
                'success': False,
                'enabled': True,
                'error': str(e)
            }
    
    def check_http(self):
        """Check HTTP availability and performance"""
        try:
            start_time = time.time()
            
            req = Request(self.target_url)
            req.add_header('User-Agent', 'NetGuard Pro Monitor/1.0')
            
            with urlopen(req, timeout=10) as response:
                content = response.read()
                response_time = (time.time() - start_time) * 1000  # Convert to ms
                
                return {
                    'success': True,
                    'status_code': response.status,
                    'response_time': response_time,
                    'content_length': len(content),
                    'headers': dict(response.headers),
                    'url': response.url
                }
        except HTTPError as e:
            return {
                'success': False,
                'status_code': e.code,
                'error': str(e),
                'response_time': 0
            }
        except URLError as e:
            return {
                'success': False,
                'error': str(e.reason),
                'response_time': 0
            }
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'response_time': 0
            }
    
    def ping_host(self):
        """Ping the host to check basic connectivity"""
        try:
            param = '-n' if platform.system().lower() == 'windows' else '-c'
            command = ['ping', param, '1', '-W', '2', self.hostname]
            
            result = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=5)
            
            if result.returncode == 0:
                output = result.stdout.decode()
                # Extract ping time
                if 'time=' in output:
                    time_str = output.split('time=')[1].split()[0]
                    ping_time = float(time_str.replace('ms', ''))
                else:
                    ping_time = 0
                
                return {
                    'success': True,
                    'ping_time': ping_time
                }
            else:
                return {
                    'success': False,
                    'error': 'Host unreachable'
                }
        except Exception as e:
            return {
                'success': False,
                'error': str(e)
            }
    
    def check_port(self, port, timeout=5):
        """Check if a specific port is open"""
        try:
            sock = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            sock.settimeout(timeout)
            result = sock.connect_ex((self.hostname, port))
            sock.close()
            return result == 0
        except:
            return False
    
    def check_security_headers(self, headers):
        """Check for important security headers"""
        security_headers = {
            'Strict-Transport-Security': False,
            'Content-Security-Policy': False,
            'X-Frame-Options': False,
            'X-Content-Type-Options': False,
            'Referrer-Policy': False,
            'Permissions-Policy': False
        }
        
        # Check headers (case-insensitive)
        headers_lower = {k.lower(): v for k, v in headers.items()}
        
        for header in security_headers.keys():
            if header.lower() in headers_lower:
                security_headers[header] = True
        
        score = (sum(security_headers.values()) / len(security_headers)) * 100
        return security_headers, score
    
    def perform_check(self):
        """Perform a complete monitoring check"""
        self.check_count += 1
        check_time = datetime.now()
        
        print(f"{Colors.GRAY}[{check_time.strftime('%Y-%m-%d %H:%M:%S')}] Performing check #{self.check_count}...{Colors.ENDC}")
        
        # Perform all checks
        dns_result = self.resolve_dns()
        ssl_result = self.check_ssl()
        http_result = self.check_http()
        ping_result = self.ping_host()
        
        # Check common ports
        ports = {
            'HTTP (80)': self.check_port(80, 3),
            'HTTPS (443)': self.check_port(443, 3),
            'FTP (21)': self.check_port(21, 2),
            'SSH (22)': self.check_port(22, 2),
        }
        
        # Analyze security headers
        security_headers = {}
        security_score = 0
        if http_result['success']:
            security_headers, security_score = self.check_security_headers(http_result['headers'])
        
        # Compile results
        results = {
            'timestamp': check_time,
            'dns': dns_result,
            'ssl': ssl_result,
            'http': http_result,
            'ping': ping_result,
            'ports': ports,
            'security_headers': security_headers,
            'security_score': security_score
        }
        
        # Add to history
        self.history.append(results)
        
        # Check for incidents
        self.check_incidents(results)
        
        return results
    
    def check_incidents(self, results):
        """Check for incidents and log them"""
        incidents = []
        
        # Website down
        if not results['http']['success']:
            incidents.append({
                'severity': 'CRITICAL',
                'message': 'Website is DOWN or unreachable',
                'timestamp': results['timestamp']
            })
        
        # DNS failure
        if not results['dns']['success']:
            incidents.append({
                'severity': 'HIGH',
                'message': 'DNS resolution failed',
                'timestamp': results['timestamp']
            })
        
        # SSL issues
        if results['ssl']['enabled'] and not results['ssl']['success']:
            incidents.append({
                'severity': 'HIGH',
                'message': 'SSL/TLS certificate issue detected',
                'timestamp': results['timestamp']
            })
        
        # SSL expiring soon
        if results['ssl'].get('days_until_expiry', 999) < 30:
            incidents.append({
                'severity': 'MEDIUM',
                'message': f"SSL certificate expires in {results['ssl']['days_until_expiry']} days",
                'timestamp': results['timestamp']
            })
        
        # Slow response time
        if results['http']['success'] and results['http']['response_time'] > 5000:
            incidents.append({
                'severity': 'MEDIUM',
                'message': f"Slow response time: {results['http']['response_time']:.0f}ms",
                'timestamp': results['timestamp']
            })
        
        # Poor security score
        if results['security_score'] < 50:
            incidents.append({
                'severity': 'LOW',
                'message': f"Low security score: {results['security_score']:.0f}%",
                'timestamp': results['timestamp']
            })
        
        # Log new incidents
        for incident in incidents:
            # Check if this is a new incident
            is_new = True
            recent_messages = [i['message'] for i in self.incident_log[-5:]] if self.incident_log else []
            if incident['message'] in recent_messages:
                is_new = False
            
            if is_new:
                self.incident_log.append(incident)
    
    def display_results(self, results):
        """Display monitoring results in terminal"""
        self.clear_screen()
        self.print_header()
        
        # Target Info
        print(f"{Colors.BOLD}Target:{Colors.ENDC} {self.target_url}")
        print(f"{Colors.BOLD}Hostname:{Colors.ENDC} {self.hostname}")
        print(f"{Colors.BOLD}Monitoring Since:{Colors.ENDC} {self.start_time.strftime('%Y-%m-%d %H:%M:%S')}")
        print(f"{Colors.BOLD}Total Checks:{Colors.ENDC} {self.check_count}")
        print(f"{Colors.BOLD}Check Interval:{Colors.ENDC} {self.check_interval} seconds")
        
        # Overall Status
        self.print_section("🌐 Overall Status")
        
        overall_status = "ONLINE" if results['http']['success'] else "OFFLINE"
        status_color = Colors.OKGREEN if results['http']['success'] else Colors.FAIL
        print(f"  Status: {status_color}{Colors.BOLD}{overall_status}{Colors.ENDC}")
        
        if results['http']['success']:
            response_time = results['http']['response_time']
            rt_color = Colors.OKGREEN if response_time < 1000 else Colors.WARNING if response_time < 3000 else Colors.FAIL
            print(f"  HTTP Status: {Colors.OKGREEN}{results['http']['status_code']}{Colors.ENDC}")
            print(f"  Response Time: {rt_color}{response_time:.2f}ms{Colors.ENDC}")
            print(f"  Content Size: {results['http']['content_length']:,} bytes")
        else:
            print(f"  {Colors.FAIL}Error: {results['http'].get('error', 'Unknown error')}{Colors.ENDC}")
        
        # Ping Status
        if results['ping']['success']:
            ping_color = Colors.OKGREEN if results['ping']['ping_time'] < 100 else Colors.WARNING
            print(f"  Ping Time: {ping_color}{results['ping']['ping_time']:.2f}ms{Colors.ENDC}")
        else:
            print(f"  Ping: {Colors.FAIL}Failed{Colors.ENDC}")
        
        # SSL/TLS Status
        self.print_section("🔐 SSL/TLS Certificate")
        
        if results['ssl']['enabled']:
            if results['ssl']['success']:
                print(f"  Status: {Colors.OKGREEN}✓ Valid{Colors.ENDC}")
                print(f"  Protocol: {results['ssl']['version']}")
                print(f"  Cipher: {results['ssl']['cipher']}")
                print(f"  Issuer: {results['ssl']['issuer'].get('organizationName', 'Unknown')}")
                print(f"  Subject: {results['ssl']['subject'].get('commonName', 'Unknown')}")
                
                days = results['ssl']['days_until_expiry']
                expiry_color = Colors.OKGREEN if days > 30 else Colors.WARNING if days > 7 else Colors.FAIL
                print(f"  Expires: {expiry_color}{results['ssl']['expires']} ({days} days){Colors.ENDC}")
            else:
                print(f"  Status: {Colors.FAIL}✗ Error{Colors.ENDC}")
                print(f"  {Colors.FAIL}Error: {results['ssl'].get('error', 'Unknown error')}{Colors.ENDC}")
        else:
            print(f"  Status: {Colors.FAIL}✗ HTTPS Not Enabled{Colors.ENDC}")
            print(f"  {Colors.WARNING}Warning: Website does not use encryption{Colors.ENDC}")
        
        # DNS Status
        self.print_section("🌐 DNS Information")
        
        if results['dns']['success']:
            print(f"  Status: {Colors.OKGREEN}✓ Resolved{Colors.ENDC}")
            
            if results['dns']['ipv4']:
                print(f"  IPv4 Addresses:")
                for ip in results['dns']['ipv4']:
                    print(f"    • {ip}")
            
            if results['dns']['ipv6']:
                print(f"  IPv6 Addresses:")
                for ip in results['dns']['ipv6'][:3]:  # Limit to 3
                    print(f"    • {ip}")
        else:
            print(f"  Status: {Colors.FAIL}✗ Failed{Colors.ENDC}")
            print(f"  {Colors.FAIL}Error: {results['dns'].get('error', 'Unknown error')}{Colors.ENDC}")
        
        # Port Status
        self.print_section("🔌 Open Ports")
        
        for port_name, is_open in results['ports'].items():
            status = f"{Colors.OKGREEN}✓ Open{Colors.ENDC}" if is_open else f"{Colors.GRAY}✗ Closed{Colors.ENDC}"
            print(f"  {port_name}: {status}")
        
        # Security Headers
        self.print_section("🛡️ Security Analysis")
        
        score_color = Colors.OKGREEN if results['security_score'] > 70 else Colors.WARNING if results['security_score'] > 40 else Colors.FAIL
        print(f"  Security Score: {score_color}{Colors.BOLD}{results['security_score']:.0f}%{Colors.ENDC}")
        
        if results['security_headers']:
            print(f"  Security Headers:")
            for header, present in results['security_headers'].items():
                status = f"{Colors.OKGREEN}✓{Colors.ENDC}" if present else f"{Colors.FAIL}✗{Colors.ENDC}"
                print(f"    {status} {header}")
        
        # Performance Statistics
        if len(self.history) > 1:
            self.print_section("📊 Performance Statistics (Last 50 checks)")
            
            successful_checks = [h for h in self.history if h['http']['success']]
            
            if successful_checks:
                response_times = [h['http']['response_time'] for h in successful_checks]
                avg_response = mean(response_times)
                min_response = min(response_times)
                max_response = max(response_times)
                
                uptime = (len(successful_checks) / len(self.history)) * 100
                uptime_color = Colors.OKGREEN if uptime > 99 else Colors.WARNING if uptime > 95 else Colors.FAIL
                
                print(f"  Uptime: {uptime_color}{Colors.BOLD}{uptime:.2f}%{Colors.ENDC} ({len(successful_checks)}/{len(self.history)} checks)")
                print(f"  Avg Response Time: {avg_response:.2f}ms")
                print(f"  Min Response Time: {min_response:.2f}ms")
                print(f"  Max Response Time: {max_response:.2f}ms")
        
        # Recent Incidents
        if self.incident_log:
            self.print_section("⚠️  Recent Incidents")
            
            recent_incidents = self.incident_log[-10:]  # Last 10 incidents
            for incident in reversed(recent_incidents):
                severity_color = {
                    'CRITICAL': Colors.FAIL,
                    'HIGH': Colors.WARNING,
                    'MEDIUM': Colors.WARNING,
                    'LOW': Colors.OKCYAN
                }.get(incident['severity'], Colors.ENDC)
                
                timestamp_str = incident['timestamp'].strftime('%Y-%m-%d %H:%M:%S')
                print(f"  {severity_color}[{incident['severity']}]{Colors.ENDC} {timestamp_str} - {incident['message']}")
        
        # Next check countdown
        print(f"\n{Colors.GRAY}{'─'*80}{Colors.ENDC}")
        print(f"{Colors.GRAY}Next check in {self.check_interval} seconds... (Press Ctrl+C to stop){Colors.ENDC}\n")
    
    def run(self):
        """Run continuous monitoring"""
        print(f"{Colors.OKGREEN}Starting continuous monitoring of {self.target_url}...{Colors.ENDC}")
        print(f"{Colors.GRAY}Interval: {self.check_interval} seconds{Colors.ENDC}\n")
        time.sleep(2)
        
        try:
            while True:
                results = self.perform_check()
                self.display_results(results)
                time.sleep(self.check_interval)
        
        except KeyboardInterrupt:
            self.print_summary()
    
    def print_summary(self):
        """Print monitoring summary on exit"""
        self.clear_screen()
        print(f"\n{Colors.OKCYAN}{'='*80}{Colors.ENDC}")
        print(f"{Colors.BOLD}{Colors.OKGREEN}Monitoring Session Summary{Colors.ENDC}")
        print(f"{Colors.OKCYAN}{'='*80}{Colors.ENDC}\n")
        
        print(f"Target: {self.target_url}")
        print(f"Duration: {datetime.now() - self.start_time}")
        print(f"Total Checks: {self.check_count}")
        
        if self.history:
            successful_checks = [h for h in self.history if h['http']['success']]
            uptime = (len(successful_checks) / len(self.history)) * 100
            
            print(f"Uptime: {uptime:.2f}%")
            print(f"Total Incidents: {len(self.incident_log)}")
            
            if successful_checks:
                response_times = [h['http']['response_time'] for h in successful_checks]
                print(f"Average Response Time: {mean(response_times):.2f}ms")
        
        print(f"\n{Colors.OKGREEN}Monitoring stopped. Goodbye!{Colors.ENDC}\n")

def main():
    """Main entry point"""
    print(f"{Colors.BOLD}{Colors.OKGREEN}")
    print("""
    ╔═══════════════════════════════════════════════════════════════╗
    ║                                                               ║
    ║        NetGuard Pro - Continuous Monitoring System            ║
    ║                                                               ║
    ║     Real-time network security & performance monitoring       ║
    ║                                                               ║
    ╚═══════════════════════════════════════════════════════════════╝
    """)
    print(Colors.ENDC)
    
    # Get target URL
    if len(sys.argv) > 1:
        target = sys.argv[1]
    else:
        target = input(f"{Colors.OKCYAN}Enter target URL to monitor (e.g., google.com): {Colors.ENDC}").strip()
    
    if not target:
        print(f"{Colors.FAIL}No URL provided. Exiting.{Colors.ENDC}")
        return
    
    # Get check interval
    if len(sys.argv) > 2:
        try:
            interval = int(sys.argv[2])
        except ValueError:
            interval = 30
    else:
        try:
            interval_input = input(f"{Colors.OKCYAN}Check interval in seconds [default: 30]: {Colors.ENDC}").strip()
            interval = int(interval_input) if interval_input else 30
        except ValueError:
            interval = 30
    
    # Create and run monitor
    monitor = NetworkMonitor(target, interval)
    monitor.run()

if __name__ == "__main__":
    main()