"""PDF 리포트 생성 모듈"""
import os
from datetime import datetime
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch, cm
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, Image
from reportlab.graphics.shapes import Drawing
from reportlab.graphics.charts.linecharts import HorizontalLineChart
from reportlab.graphics.charts.barcharts import VerticalBarChart
from reportlab.graphics.charts.piecharts import Pie
from reportlab.graphics.widgets.markers import makeMarker
from reportlab.lib.enums import TA_CENTER, TA_LEFT
import io

class PDFReportGenerator:
    """PDF 리포트 생성 클래스"""
    
    def __init__(self, output_dir: str = None):
        self.output_dir = output_dir or os.path.join(os.getcwd(), 'reports')
        os.makedirs(self.output_dir, exist_ok=True)
        self.styles = getSampleStyleSheet()
        self._setup_custom_styles()
    
    def _setup_custom_styles(self):
        """커스텀 스타일 설정"""
        self.styles.add(ParagraphStyle(
            name='CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            spaceAfter=30,
            alignment=TA_CENTER,
            textColor=colors.HexColor('#2563eb')
        ))
        
        self.styles.add(ParagraphStyle(
            name='SectionTitle',
            parent=self.styles['Heading2'],
            fontSize=16,
            spaceBefore=20,
            spaceAfter=10,
            textColor=colors.HexColor('#1f2937')
        ))
        
        self.styles.add(ParagraphStyle(
            name='SubSection',
            parent=self.styles['Heading3'],
            fontSize=12,
            spaceBefore=10,
            spaceAfter=5,
            textColor=colors.HexColor('#4b5563')
        ))
    
    def generate_report(self, monitoring_data: dict, duration_minutes: int = 5) -> str:
        """모니터링 데이터로 PDF 리포트 생성"""
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        filename = f'system_report_{timestamp}.pdf'
        filepath = os.path.join(self.output_dir, filename)
        
        doc = SimpleDocTemplate(
            filepath,
            pagesize=A4,
            rightMargin=1.5*cm,
            leftMargin=1.5*cm,
            topMargin=2*cm,
            bottomMargin=2*cm
        )
        
        story = []
        
        # 제목
        story.append(Paragraph('시스템 리소스 모니터링 리포트', self.styles['CustomTitle']))
        story.append(Spacer(1, 20))
        
        # 리포트 정보
        report_info = [
            ['생성 일시', datetime.now().strftime('%Y-%m-%d %H:%M:%S')],
            ['모니터링 기간', f'{duration_minutes}분'],
            ['데이터 포인트 수', str(len(monitoring_data.get('history', [])))]
        ]
        
        info_table = Table(report_info, colWidths=[3*cm, 6*cm])
        info_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (0, -1), colors.HexColor('#f3f4f6')),
            ('TEXTCOLOR', (0, 0), (-1, -1), colors.HexColor('#1f2937')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('PADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e5e7eb')),
        ]))
        story.append(info_table)
        story.append(Spacer(1, 30))
        
        # 요약 섹션
        story.append(Paragraph('📊 요약 통계', self.styles['SectionTitle']))
        story.append(self._create_summary_table(monitoring_data))
        story.append(Spacer(1, 20))
        
        # CPU 섹션
        story.append(Paragraph('🖥️ CPU 분석', self.styles['SectionTitle']))
        story.append(self._create_cpu_section(monitoring_data))
        story.append(Spacer(1, 20))
        
        # GPU 섹션 (있는 경우)
        if monitoring_data.get('gpu', {}).get('available'):
            story.append(Paragraph('🎮 GPU 분석', self.styles['SectionTitle']))
            story.append(self._create_gpu_section(monitoring_data))
            story.append(Spacer(1, 20))
        
        # 메모리 섹션
        story.append(Paragraph('💾 메모리 분석', self.styles['SectionTitle']))
        story.append(self._create_memory_section(monitoring_data))
        story.append(Spacer(1, 20))
        
        # 디스크 섹션
        story.append(Paragraph('💿 디스크 분석', self.styles['SectionTitle']))
        story.append(self._create_disk_section(monitoring_data))
        story.append(Spacer(1, 20))
        
        # 네트워크 섹션
        story.append(Paragraph('🌐 네트워크 분석', self.styles['SectionTitle']))
        story.append(self._create_network_section(monitoring_data))
        story.append(Spacer(1, 20))
        
        # 프로세스 섹션
        story.append(Paragraph('⚙️ 상위 프로세스', self.styles['SectionTitle']))
        story.append(self._create_process_section(monitoring_data))
        
        # PDF 생성
        doc.build(story)
        
        return filepath
    
    def _safe_get(self, obj, *keys, default=0):
        """안전한 중첩 딕셔너리 접근"""
        try:
            for key in keys:
                if isinstance(obj, dict):
                    obj = obj.get(key, {})
                else:
                    return default
            return obj if obj and obj not in [{}, None] else default
        except (TypeError, AttributeError):
            return default

    def _create_summary_table(self, data: dict) -> Table:
        """요약 통계 테이블 생성"""
        history = data.get('history', [])

        if not history:
            return Paragraph('데이터 없음', self.styles['Normal'])

        # 통계 계산 - 안전한 접근
        cpu_values = [self._safe_get(h, 'cpu', 'percent', default=0) for h in history]
        memory_values = [self._safe_get(h, 'memory', 'virtual', 'percent', default=0) for h in history]
        
        summary_data = [
            ['지표', '평균', '최소', '최대'],
            ['CPU 사용률 (%)', 
             f'{sum(cpu_values)/len(cpu_values):.1f}',
             f'{min(cpu_values):.1f}',
             f'{max(cpu_values):.1f}'],
            ['메모리 사용률 (%)',
             f'{sum(memory_values)/len(memory_values):.1f}',
             f'{min(memory_values):.1f}',
             f'{max(memory_values):.1f}'],
        ]
        
        # GPU 통계 추가
        if data.get('gpu', {}).get('available'):
            gpu_values = []
            for h in history:
                gpus = self._safe_get(h, 'gpu', 'gpus', default=[])
                if gpus and len(gpus) > 0:
                    percent = self._safe_get(gpus[0], 'percent', default=0)
                    if percent > 0:
                        gpu_values.append(percent)

            if gpu_values:
                summary_data.append([
                    'GPU 사용률 (%)',
                    f'{sum(gpu_values)/len(gpu_values):.1f}',
                    f'{min(gpu_values):.1f}',
                    f'{max(gpu_values):.1f}'
                ])
        
        table = Table(summary_data, colWidths=[4*cm, 3*cm, 3*cm, 3*cm])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2563eb')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('BACKGROUND', (0, 1), (0, -1), colors.HexColor('#f3f4f6')),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('PADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e5e7eb')),
        ]))
        
        return table
    
    def _create_cpu_section(self, data: dict) -> Table:
        """CPU 섹션 테이블"""
        latest = self._safe_get(data, 'latest', 'cpu', default={})

        cpu_data = [
            ['항목', '값'],
            ['현재 사용률', f"{self._safe_get(latest, 'percent', default=0)}%"],
            ['물리 코어', f"{self._safe_get(latest, 'cores', 'physical', default='N/A')}개"],
            ['논리 코어', f"{self._safe_get(latest, 'cores', 'logical', default='N/A')}개"],
            ['현재 주파수', f"{self._safe_get(latest, 'frequency', 'current', default=0)} MHz"],
            ['온도', f"{self._safe_get(latest, 'temperature', default='N/A')}°C" if self._safe_get(latest, 'temperature') else 'N/A'],
        ]
        
        table = Table(cpu_data, colWidths=[5*cm, 5*cm])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#10b981')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('PADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e5e7eb')),
        ]))
        
        return table
    
    def _create_gpu_section(self, data: dict) -> Table:
        """GPU 섹션 테이블"""
        latest_gpu = self._safe_get(data, 'latest', 'gpu', default={})
        gpus = self._safe_get(latest_gpu, 'gpus', default=[])

        if not gpus or len(gpus) == 0:
            return Paragraph('GPU 정보 없음', self.styles['Normal'])

        gpu = gpus[0]  # 첫 번째 GPU

        gpu_data = [
            ['항목', '값'],
            ['GPU 이름', self._safe_get(gpu, 'name', default='N/A')],
            ['사용률', f"{self._safe_get(gpu, 'percent', default=0)}%"],
            ['VRAM 사용', f"{self._safe_get(gpu, 'memory', 'used', default=0):.1f} / {self._safe_get(gpu, 'memory', 'total', default=0):.1f} GB"],
            ['온도', f"{self._safe_get(gpu, 'temperature', default='N/A')}°C" if self._safe_get(gpu, 'temperature') else 'N/A'],
            ['전력 소비', f"{self._safe_get(gpu, 'power', 'current', default='N/A')} W" if self._safe_get(gpu, 'power', 'current') else 'N/A'],
        ]
        
        table = Table(gpu_data, colWidths=[5*cm, 8*cm])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#8b5cf6')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('PADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e5e7eb')),
        ]))
        
        return table
    
    def _create_memory_section(self, data: dict) -> Table:
        """메모리 섹션 테이블"""
        latest = self._safe_get(data, 'latest', 'memory', 'virtual', default={})

        memory_data = [
            ['항목', '값'],
            ['총 메모리', f"{self._safe_get(latest, 'total', default=0):.1f} GB"],
            ['사용 중', f"{self._safe_get(latest, 'used', default=0):.1f} GB"],
            ['사용 가능', f"{self._safe_get(latest, 'available', default=0):.1f} GB"],
            ['사용률', f"{self._safe_get(latest, 'percent', default=0)}%"],
        ]
        
        table = Table(memory_data, colWidths=[5*cm, 5*cm])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#f59e0b')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('PADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e5e7eb')),
        ]))
        
        return table
    
    def _create_disk_section(self, data: dict) -> Table:
        """디스크 섹션 테이블"""
        partitions = self._safe_get(data, 'latest', 'disk', 'partitions', default=[])

        disk_data = [['드라이브', '총 용량', '사용 중', '사용 가능', '사용률']]

        for p in partitions[:5]:  # 최대 5개 파티션
            if isinstance(p, dict):
                disk_data.append([
                    self._safe_get(p, 'device', default='N/A'),
                    f"{self._safe_get(p, 'total', default=0):.1f} GB",
                    f"{self._safe_get(p, 'used', default=0):.1f} GB",
                    f"{self._safe_get(p, 'free', default=0):.1f} GB",
                    f"{self._safe_get(p, 'percent', default=0)}%"
                ])
        
        if len(disk_data) == 1:
            disk_data.append(['N/A', 'N/A', 'N/A', 'N/A', 'N/A'])
        
        table = Table(disk_data, colWidths=[2.5*cm, 2.5*cm, 2.5*cm, 2.5*cm, 2*cm])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#ec4899')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('PADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e5e7eb')),
        ]))
        
        return table
    
    def _create_network_section(self, data: dict) -> Table:
        """네트워크 섹션 테이블"""
        latest = self._safe_get(data, 'latest', 'network', 'io', default={})

        network_data = [
            ['항목', '값'],
            ['총 전송량', f"{self._safe_get(latest, 'total_sent_gb', default=0):.2f} GB"],
            ['총 수신량', f"{self._safe_get(latest, 'total_recv_gb', default=0):.2f} GB"],
            ['현재 업로드 속도', f"{self._safe_get(latest, 'upload_speed', default=0):.2f} MB/s"],
            ['현재 다운로드 속도', f"{self._safe_get(latest, 'download_speed', default=0):.2f} MB/s"],
        ]
        
        table = Table(network_data, colWidths=[5*cm, 5*cm])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#06b6d4')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTSIZE', (0, 0), (-1, -1), 10),
            ('PADDING', (0, 0), (-1, -1), 8),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e5e7eb')),
        ]))
        
        return table
    
    def _create_process_section(self, data: dict) -> Table:
        """프로세스 섹션 테이블"""
        processes = self._safe_get(data, 'latest', 'processes', default={})
        top_cpu = self._safe_get(processes, 'top_cpu', default=[])[:5]

        process_data = [['순위', '프로세스 이름', 'PID', 'CPU %', '메모리 %']]

        for i, p in enumerate(top_cpu, 1):
            if isinstance(p, dict):
                process_data.append([
                    str(i),
                    str(self._safe_get(p, 'name', default='N/A'))[:20],
                    str(self._safe_get(p, 'pid', default='N/A')),
                    f"{self._safe_get(p, 'cpu_percent', default=0)}%",
                    f"{self._safe_get(p, 'memory_percent', default=0):.1f}%"
                ])
        
        if len(process_data) == 1:
            process_data.append(['N/A', 'N/A', 'N/A', 'N/A', 'N/A'])
        
        table = Table(process_data, colWidths=[1.5*cm, 5*cm, 2*cm, 2*cm, 2.5*cm])
        table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#6366f1')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTSIZE', (0, 0), (-1, -1), 9),
            ('PADDING', (0, 0), (-1, -1), 6),
            ('GRID', (0, 0), (-1, -1), 1, colors.HexColor('#e5e7eb')),
        ]))
        
        return table
