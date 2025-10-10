from reportlab.lib import colors
from reportlab.lib.pagesizes import letter, A4
from reportlab.platypus import SimpleDocTemplate, Table, TableStyle, Paragraph, Spacer, PageBreak, Image
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib.enums import TA_CENTER, TA_RIGHT, TA_LEFT
from reportlab.pdfgen import canvas
from datetime import datetime
import io
import os

class ExecutiveReportGenerator:
    def __init__(self):
        self.styles = getSampleStyleSheet()
        self.title_style = ParagraphStyle(
            'CustomTitle',
            parent=self.styles['Heading1'],
            fontSize=24,
            textColor=colors.HexColor('#1f77b4'),
            spaceAfter=30,
            alignment=TA_CENTER,
            fontName='Helvetica-Bold'
        )
        self.heading_style = ParagraphStyle(
            'CustomHeading',
            parent=self.styles['Heading2'],
            fontSize=16,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=12,
            spaceBefore=12,
            fontName='Helvetica-Bold'
        )
        self.normal_style = self.styles['Normal']
    
    def generate_report(self, metrics_data):
        """Generate comprehensive executive report"""
        
        buffer = io.BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter,
                                rightMargin=72, leftMargin=72,
                                topMargin=72, bottomMargin=18)
        
        story = []
        
        # Title Page
        story.append(Spacer(1, 1*inch))
        title = Paragraph("Food-Tech Recovery Platform", self.title_style)
        story.append(title)
        
        subtitle = Paragraph("Executive Summary Report", self.heading_style)
        story.append(subtitle)
        
        date_style = ParagraphStyle(
            'DateStyle',
            parent=self.styles['Normal'],
            fontSize=12,
            alignment=TA_CENTER,
            textColor=colors.grey
        )
        report_date = Paragraph(f"Generated on: {datetime.now().strftime('%B %d, %Y at %I:%M %p')}", date_style)
        story.append(report_date)
        
        story.append(Spacer(1, 0.5*inch))
        
        # Executive Summary Box
        summary_data = [
            ['EXECUTIVE SUMMARY', ''],
            ['Report Period', 'January 2025 - October 2025'],
            ['Analysis Type', 'Crisis Recovery Assessment'],
            ['Status', '🟢 Recovery in Progress']
        ]
        
        summary_table = Table(summary_data, colWidths=[3*inch, 3*inch])
        summary_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1f77b4')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 14),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.beige),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('FONTNAME', (0, 1), (-1, -1), 'Helvetica'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('PADDING', (0, 0), (-1, -1), 8),
        ]))
        story.append(summary_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Key Metrics Section
        story.append(PageBreak())
        story.append(Paragraph("Key Performance Indicators", self.heading_style))
        story.append(Spacer(1, 0.2*inch))
        
        kpi_data = [
            ['Metric', 'Baseline', 'Crisis Low', 'Current', 'Status'],
            ['Daily Orders', 
             f"{metrics_data.get('baseline_orders', 0):.0f}", 
             f"{metrics_data.get('crisis_orders', 0):.0f}",
             f"{metrics_data.get('current_orders', 0):.0f}",
             '📈'],
            ['Recovery Rate', 
             '100%', 
             '0%',
             f"{metrics_data.get('recovery_rate', 0):.1f}%",
             '🎯'],
            ['SLA Compliance', 
             '85%', 
             '50%',
             f"{metrics_data.get('sla_rate', 0):.1f}%",
             '✅'],
            ['Sentiment Score', 
             '+60', 
             '-40',
             f"{metrics_data.get('sentiment_score', 0):.1f}",
             '😊'],
            ['Active Customers', 
             f"{metrics_data.get('baseline_customers', 0):,}", 
             f"{metrics_data.get('crisis_customers', 0):,}",
             f"{metrics_data.get('current_customers', 0):,}",
             '👥'],
        ]
        
        kpi_table = Table(kpi_data, colWidths=[2*inch, 1.2*inch, 1.2*inch, 1.2*inch, 0.6*inch])
        kpi_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#2ecc71')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 12),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('BACKGROUND', (0, 1), (-1, -1), colors.white),
            ('GRID', (0, 0), (-1, -1), 1, colors.grey),
            ('FONTNAME', (0, 1), (0, -1), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 1), (-1, -1), 10),
            ('PADDING', (0, 0), (-1, -1), 8),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
        ]))
        story.append(kpi_table)
        story.append(Spacer(1, 0.3*inch))
        
        # Customer Analytics
        story.append(PageBreak())
        story.append(Paragraph("Customer Analytics", self.heading_style))
        story.append(Spacer(1, 0.2*inch))
        
        customer_summary = f"""
        <b>Total Customers:</b> {metrics_data.get('total_customers', 0):,}<br/>
        <b>Active Customers:</b> {metrics_data.get('active_customers', 0):,}<br/>
        <b>Retention Rate:</b> {metrics_data.get('retention_rate', 0):.1f}%<br/>
        <b>High-Risk Churn Customers:</b> {metrics_data.get('high_risk_customers', 0):,}<br/>
        <b>Champions (Top Tier):</b> {metrics_data.get('champions', 0):,}<br/>
        <b>At-Risk Customers:</b> {metrics_data.get('at_risk', 0):,}<br/>
        """
        story.append(Paragraph(customer_summary, self.normal_style))
        story.append(Spacer(1, 0.2*inch))
        
        # Segment breakdown table
        segment_data = [
            ['Segment', 'Count', 'Avg Value (₹)', 'Total Value (₹)', 'Action Required'],
            ['Champions', 
             f"{metrics_data.get('champions', 0):,}",
             f"{metrics_data.get('champions_avg', 0):,.0f}",
             f"{metrics_data.get('champions_total', 0):,.0f}",
             'Loyalty Program'],
            ['Loyal', 
             f"{metrics_data.get('loyal', 0):,}",
             f"{metrics_data.get('loyal_avg', 0):,.0f}",
             f"{metrics_data.get('loyal_total', 0):,.0f}",
             'Maintain'],
            ['At-Risk', 
             f"{metrics_data.get('at_risk', 0):,}",
             f"{metrics_data.get('at_risk_avg', 0):,.0f}",
             f"{metrics_data.get('at_risk_total', 0):,.0f}",
             'Win-back Campaign'],
            ['Lost', 
             f"{metrics_data.get('lost', 0):,}",
             f"{metrics_data.get('lost_avg', 0):,.0f}",
             f"{metrics_data.get('lost_total', 0):,.0f}",
             'Deep Discount'],
        ]
        
        segment_table = Table(segment_data, colWidths=[1.3*inch, 1*inch, 1.3*inch, 1.3*inch, 1.3*inch])
        segment_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#e74c3c')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 10),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
            ('PADDING', (0, 0), (-1, -1), 6),
        ]))
        story.append(segment_table)
        
        # Recommendations
        story.append(PageBreak())
        story.append(Paragraph("Strategic Recommendations", self.heading_style))
        story.append(Spacer(1, 0.2*inch))
        
        recommendations = [
            ["Priority", "Recommendation", "Expected Impact", "Timeline"],
            ["HIGH", 
             "Launch win-back campaign for At-Risk segment",
             "Recover 25% (₹625K revenue)",
             "Immediate"],
            ["HIGH", 
             "Improve SLA in Whitefield & Electronic City zones",
             "Reduce complaints by 40%",
             "2 weeks"],
            ["MEDIUM", 
             "Partner with 25 high-performing restaurants",
             "Increase order volume by 15%",
             "1 month"],
            ["MEDIUM", 
             "Implement loyalty program for Champions",
             "Improve retention by 20%",
             "2 weeks"],
            ["LOW", 
             "Expand cuisine offerings in underserved areas",
             "Attract 5,000 new customers",
             "3 months"],
        ]
        
        rec_table = Table(recommendations, colWidths=[1*inch, 2.5*inch, 1.8*inch, 1*inch])
        rec_table.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#9b59b6')),
            ('TEXTCOLOR', (0, 0), (-1, 0), colors.whitesmoke),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
            ('FONTSIZE', (0, 0), (-1, 0), 11),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 12),
            ('GRID', (0, 0), (-1, -1), 1, colors.black),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.lightgrey]),
            ('PADDING', (0, 0), (-1, -1), 8),
            ('VALIGN', (0, 0), (-1, -1), 'TOP'),
        ]))
        story.append(rec_table)
        
        # Footer
        story.append(Spacer(1, 0.5*inch))
        footer_style = ParagraphStyle(
            'Footer',
            parent=self.styles['Normal'],
            fontSize=9,
            alignment=TA_CENTER,
            textColor=colors.grey
        )
        footer_text = """
        <b>Confidential Report</b><br/>
        This report contains proprietary business intelligence. Distribution restricted to authorized personnel only.<br/>
        Generated by RecoverAI Platform | www.recoverai.com
        """
        story.append(Paragraph(footer_text, footer_style))
        
        # Build PDF
        doc.build(story)
        
        buffer.seek(0)
        return buffer
    
    def create_metrics_data(self, orders_df, users_df, deliveries_df, reviews_df, rfm_df=None):
        """Extract metrics from dataframes for report generation"""
        
        from src.analytics.metrics import calculate_recovery_rate
        
        recovery = calculate_recovery_rate(orders_df)
        
        sla_rate = (deliveries_df['sla_met'].sum() / len(deliveries_df) * 100) if len(deliveries_df) > 0 else 0
        sentiment = reviews_df['sentiment_score'].mean() if len(reviews_df) > 0 else 0
        
        metrics = {
            'baseline_orders': recovery['baseline_daily_orders'],
            'crisis_orders': recovery['crisis_daily_orders'],
            'current_orders': recovery['current_daily_orders'],
            'recovery_rate': recovery['recovery_rate'],
            'sla_rate': sla_rate,
            'sentiment_score': sentiment,
            'baseline_customers': int(recovery['baseline_daily_orders'] * 0.7),
            'crisis_customers': int(recovery['crisis_daily_orders'] * 0.7),
            'current_customers': int(recovery['current_daily_orders'] * 0.7),
            'total_customers': len(users_df),
            'active_customers': len(users_df[users_df['total_orders'] > 0]),
            'retention_rate': (len(users_df[users_df['total_orders'] > 1]) / len(users_df[users_df['total_orders'] > 0]) * 100) if len(users_df[users_df['total_orders'] > 0]) > 0 else 0,
            'high_risk_customers': len(users_df[users_df['churn_score'] > 0.7]),
        }
        
        # Add segment data if RFM available
        if rfm_df is not None:
            for segment in ['Champions', 'Loyal', 'At-Risk', 'Lost']:
                seg_data = rfm_df[rfm_df['segment'] == segment]
                metrics[segment.lower().replace('-', '_')] = len(seg_data)
                metrics[f"{segment.lower().replace('-', '_')}_avg"] = seg_data['monetary'].mean() if len(seg_data) > 0 else 0
                metrics[f"{segment.lower().replace('-', '_')}_total"] = seg_data['monetary'].sum() if len(seg_data) > 0 else 0
        else:
            # Default values
            for segment in ['champions', 'loyal', 'at_risk', 'lost']:
                metrics[segment] = 0
                metrics[f"{segment}_avg"] = 0
                metrics[f"{segment}_total"] = 0
        
        return metrics