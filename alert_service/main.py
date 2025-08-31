from fastapi import FastAPI, HTTPException, BackgroundTasks
from pydantic import BaseModel, EmailStr
import pandas as pd
import numpy as np
import requests
import logging
from typing import List, Dict, Any, Optional
import json
from datetime import datetime, timedelta
import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
import os
from enum import Enum

# Configure logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

app = FastAPI(title="Alert Service", description="Notification and alert system for dropout predictions")

# Enums
class AlertType(str, Enum):
    HIGH_RISK = "high_risk"
    MEDIUM_RISK = "medium_risk"
    ATTENDANCE_DROP = "attendance_drop"
    GRADE_DROP = "grade_drop"
    INTERVENTION_NEEDED = "intervention_needed"

class AlertPriority(str, Enum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"

class NotificationChannel(str, Enum):
    EMAIL = "email"
    SMS = "sms"
    WEBHOOK = "webhook"
    IN_APP = "in_app"

# Pydantic models
class StudentAlert(BaseModel):
    student_id: int
    student_name: Optional[str] = None
    alert_type: AlertType
    priority: AlertPriority
    risk_score: Optional[float] = None
    message: str
    details: Optional[Dict[str, Any]] = None
    created_at: Optional[datetime] = None

class AlertRequest(BaseModel):
    alerts: List[StudentAlert]
    notification_channels: List[NotificationChannel] = [NotificationChannel.EMAIL]
    recipients: Optional[List[str]] = None

class NotificationConfig(BaseModel):
    email_enabled: bool = True
    email_smtp_server: str = "smtp.gmail.com"
    email_smtp_port: int = 587
    email_username: Optional[str] = None
    email_password: Optional[str] = None
    webhook_url: Optional[str] = None
    sms_api_key: Optional[str] = None

class AlertResponse(BaseModel):
    alerts_processed: int
    notifications_sent: int
    failed_notifications: int
    alert_ids: List[str]
    status: str

# Global storage
alerts_database = []
notification_config = NotificationConfig()

@app.get("/")
def read_root():
    return {"message": "Alert Service is running", "version": "1.0.0"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "alert-service"}

@app.post("/send-alerts", response_model=AlertResponse)
def send_alerts(request: AlertRequest, background_tasks: BackgroundTasks):
    """
    Process and send alerts for at-risk students
    """
    try:
        logger.info(f"Processing {len(request.alerts)} alerts")
        
        alert_ids = []
        processed_alerts = []
        
        for alert in request.alerts:
            # Generate alert ID
            alert_id = f"alert_{alert.student_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}"
            alert_ids.append(alert_id)
            
            # Set creation time if not provided
            if not alert.created_at:
                alert.created_at = datetime.now()
            
            # Store alert
            alert_data = {
                "alert_id": alert_id,
                "student_id": alert.student_id,
                "student_name": alert.student_name,
                "alert_type": alert.alert_type,
                "priority": alert.priority,
                "risk_score": alert.risk_score,
                "message": alert.message,
                "details": alert.details,
                "created_at": alert.created_at,
                "status": "pending"
            }
            
            alerts_database.append(alert_data)
            processed_alerts.append(alert_data)
        
        # Send notifications in background
        for channel in request.notification_channels:
            background_tasks.add_task(
                send_notifications,
                processed_alerts,
                channel,
                request.recipients
            )
        
        logger.info(f"Successfully processed {len(processed_alerts)} alerts")
        
        return AlertResponse(
            alerts_processed=len(processed_alerts),
            notifications_sent=len(request.notification_channels) * len(processed_alerts),
            failed_notifications=0,
            alert_ids=alert_ids,
            status="success"
        )
        
    except Exception as e:
        logger.error(f"Alert processing error: {str(e)}")
        raise HTTPException(status_code=500, detail=f"Alert processing failed: {str(e)}")

async def send_notifications(alerts: List[Dict], channel: NotificationChannel, recipients: Optional[List[str]]):
    """Send notifications through specified channel"""
    try:
        if channel == NotificationChannel.EMAIL:
            await send_email_notifications(alerts, recipients)
        elif channel == NotificationChannel.WEBHOOK:
            await send_webhook_notifications(alerts)
        elif channel == NotificationChannel.SMS:
            await send_sms_notifications(alerts, recipients)
        elif channel == NotificationChannel.IN_APP:
            await send_in_app_notifications(alerts)
        
        # Update alert status
        for alert in alerts:
            alert["status"] = "sent"
            
    except Exception as e:
        logger.error(f"Notification sending error for {channel}: {str(e)}")
        for alert in alerts:
            alert["status"] = "failed"

async def send_email_notifications(alerts: List[Dict], recipients: Optional[List[str]]):
    """Send email notifications"""
    if not notification_config.email_enabled:
        logger.info("Email notifications disabled")
        return
    
    # Default recipients (in real app, these would come from user management)
    if not recipients:
        recipients = ["admin@school.edu", "counselor@school.edu"]
    
    try:
        # Group alerts by priority
        high_priority_alerts = [a for a in alerts if a["priority"] in ["high", "critical"]]
        other_alerts = [a for a in alerts if a["priority"] not in ["high", "critical"]]
        
        # Send high priority alerts immediately
        if high_priority_alerts:
            subject = f"🚨 URGENT: {len(high_priority_alerts)} High-Risk Student Alert(s)"
            body = create_email_body(high_priority_alerts, urgent=True)
            
            for recipient in recipients:
                send_email(recipient, subject, body)
        
        # Send other alerts in summary
        if other_alerts:
            subject = f"📊 Student Risk Alert Summary - {len(other_alerts)} Alert(s)"
            body = create_email_body(other_alerts, urgent=False)
            
            for recipient in recipients:
                send_email(recipient, subject, body)
                
        logger.info(f"Email notifications sent to {len(recipients)} recipients")
        
    except Exception as e:
        logger.error(f"Email notification error: {str(e)}")

def send_email(recipient: str, subject: str, body: str):
    """Send individual email"""
    try:
        # Mock email sending (in real app, use actual SMTP)
        logger.info(f"📧 Email sent to {recipient}: {subject}")
        
        # Uncomment below for actual email sending
        """
        msg = MIMEMultipart()
        msg['From'] = notification_config.email_username
        msg['To'] = recipient
        msg['Subject'] = subject
        
        msg.attach(MIMEText(body, 'html'))
        
        server = smtplib.SMTP(notification_config.email_smtp_server, notification_config.email_smtp_port)
        server.starttls()
        server.login(notification_config.email_username, notification_config.email_password)
        server.send_message(msg)
        server.quit()
        """
        
    except Exception as e:
        logger.error(f"Failed to send email to {recipient}: {str(e)}")

def create_email_body(alerts: List[Dict], urgent: bool = False) -> str:
    """Create HTML email body"""
    urgency_style = "background-color: #ff4444; color: white;" if urgent else "background-color: #f8f9fa;"
    urgency_text = "URGENT ACTION REQUIRED" if urgent else "Regular Alert Summary"
    
    html = f"""
    <html>
    <head>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 20px; }}
            .header {{ {urgency_style} padding: 15px; border-radius: 5px; margin-bottom: 20px; }}
            .alert {{ border: 1px solid #ddd; margin: 10px 0; padding: 15px; border-radius: 5px; }}
            .high-risk {{ border-left: 5px solid #ff4444; }}
            .medium-risk {{ border-left: 5px solid #ffaa00; }}
            .low-risk {{ border-left: 5px solid #44ff44; }}
            .details {{ background-color: #f8f9fa; padding: 10px; margin-top: 10px; border-radius: 3px; }}
        </style>
    </head>
    <body>
        <div class="header">
            <h2>🎓 Student Dropout Risk Alert System</h2>
            <p><strong>{urgency_text}</strong></p>
            <p>Generated on: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
        </div>
        
        <h3>Alert Summary</h3>
        <p>Total Alerts: <strong>{len(alerts)}</strong></p>
    """
    
    for alert in alerts:
        risk_class = f"{alert['priority']}-risk"
        risk_emoji = {"critical": "🔴", "high": "🟠", "medium": "🟡", "low": "🟢"}.get(alert['priority'], "⚪")
        
        html += f"""
        <div class="alert {risk_class}">
            <h4>{risk_emoji} Student ID: {alert['student_id']} - {alert.get('student_name', 'Unknown')}</h4>
            <p><strong>Alert Type:</strong> {alert['alert_type'].replace('_', ' ').title()}</p>
            <p><strong>Priority:</strong> {alert['priority'].title()}</p>
            <p><strong>Risk Score:</strong> {alert.get('risk_score', 'N/A')}</p>
            <p><strong>Message:</strong> {alert['message']}</p>
            
            {f'<div class="details"><strong>Details:</strong><br>{format_alert_details(alert.get("details", {}))}</div>' if alert.get('details') else ''}
        </div>
        """
    
    html += """
        <hr>
        <p><em>This is an automated alert from the Student Dropout Detection System. Please take appropriate action for high-risk students.</em></p>
    </body>
    </html>
    """
    
    return html

def format_alert_details(details: Dict[str, Any]) -> str:
    """Format alert details for email"""
    if not details:
        return "No additional details available."
    
    formatted = []
    for key, value in details.items():
        key_formatted = key.replace('_', ' ').title()
        formatted.append(f"• {key_formatted}: {value}")
    
    return "<br>".join(formatted)

async def send_webhook_notifications(alerts: List[Dict]):
    """Send webhook notifications"""
    if not notification_config.webhook_url:
        logger.info("Webhook URL not configured")
        return
    
    try:
        payload = {
            "timestamp": datetime.now().isoformat(),
            "alert_count": len(alerts),
            "alerts": alerts
        }
        
        # Mock webhook call
        logger.info(f"🔗 Webhook notification sent: {len(alerts)} alerts")
        
        # Uncomment for actual webhook
        """
        response = requests.post(
            notification_config.webhook_url,
            json=payload,
            timeout=10
        )
        response.raise_for_status()
        """
        
    except Exception as e:
        logger.error(f"Webhook notification error: {str(e)}")

async def send_sms_notifications(alerts: List[Dict], recipients: Optional[List[str]]):
    """Send SMS notifications"""
    if not notification_config.sms_api_key:
        logger.info("SMS API key not configured")
        return
    
    try:
        high_priority_alerts = [a for a in alerts if a["priority"] in ["high", "critical"]]
        
        if high_priority_alerts and recipients:
            message = f"URGENT: {len(high_priority_alerts)} high-risk student(s) detected. Check the dashboard immediately."
            
            for recipient in recipients:
                # Mock SMS sending
                logger.info(f"📱 SMS sent to {recipient}: {message[:50]}...")
        
    except Exception as e:
        logger.error(f"SMS notification error: {str(e)}")

async def send_in_app_notifications(alerts: List[Dict]):
    """Send in-app notifications"""
    try:
        # Store notifications for in-app display
        for alert in alerts:
            notification = {
                "id": f"notif_{alert['alert_id']}",
                "title": f"Student Alert: {alert.get('student_name', f'ID {alert['student_id']}')}",
                "message": alert['message'],
                "priority": alert['priority'],
                "timestamp": datetime.now().isoformat(),
                "read": False
            }
            
            # In real app, store in database or cache
            logger.info(f"📱 In-app notification created: {notification['title']}")
        
    except Exception as e:
        logger.error(f"In-app notification error: {str(e)}")

@app.get("/alerts")
def get_alerts(
    limit: int = 50,
    priority: Optional[AlertPriority] = None,
    alert_type: Optional[AlertType] = None,
    student_id: Optional[int] = None
):
    """Get stored alerts with filtering"""
    filtered_alerts = alerts_database.copy()
    
    # Apply filters
    if priority:
        filtered_alerts = [a for a in filtered_alerts if a["priority"] == priority]
    
    if alert_type:
        filtered_alerts = [a for a in filtered_alerts if a["alert_type"] == alert_type]
    
    if student_id:
        filtered_alerts = [a for a in filtered_alerts if a["student_id"] == student_id]
    
    # Sort by creation time (newest first)
    filtered_alerts.sort(key=lambda x: x["created_at"], reverse=True)
    
    # Limit results
    filtered_alerts = filtered_alerts[:limit]
    
    return {
        "alerts": filtered_alerts,
        "total_count": len(filtered_alerts),
        "filters_applied": {
            "priority": priority,
            "alert_type": alert_type,
            "student_id": student_id,
            "limit": limit
        }
    }

@app.get("/alerts/stats")
def get_alert_statistics():
    """Get alert statistics"""
    if not alerts_database:
        return {"message": "No alerts in database"}
    
    # Calculate statistics
    total_alerts = len(alerts_database)
    priority_counts = {}
    type_counts = {}
    
    for alert in alerts_database:
        priority = alert["priority"]
        alert_type = alert["alert_type"]
        
        priority_counts[priority] = priority_counts.get(priority, 0) + 1
        type_counts[alert_type] = type_counts.get(alert_type, 0) + 1
    
    # Recent alerts (last 24 hours)
    recent_cutoff = datetime.now() - timedelta(hours=24)
    recent_alerts = [
        a for a in alerts_database 
        if isinstance(a["created_at"], datetime) and a["created_at"] > recent_cutoff
    ]
    
    return {
        "total_alerts": total_alerts,
        "recent_alerts_24h": len(recent_alerts),
        "priority_distribution": priority_counts,
        "type_distribution": type_counts,
        "average_risk_score": np.mean([
            a["risk_score"] for a in alerts_database 
            if a["risk_score"] is not None
        ]) if any(a["risk_score"] is not None for a in alerts_database) else None
    }

@app.post("/config/notification")
def update_notification_config(config: NotificationConfig):
    """Update notification configuration"""
    global notification_config
    notification_config = config
    
    return {
        "message": "Notification configuration updated",
        "config": {
            "email_enabled": config.email_enabled,
            "webhook_configured": bool(config.webhook_url),
            "sms_configured": bool(config.sms_api_key)
        }
    }

@app.get("/config/notification")
def get_notification_config():
    """Get current notification configuration"""
    return {
        "email_enabled": notification_config.email_enabled,
        "email_smtp_server": notification_config.email_smtp_server,
        "email_smtp_port": notification_config.email_smtp_port,
        "webhook_configured": bool(notification_config.webhook_url),
        "sms_configured": bool(notification_config.sms_api_key)
    }

@app.delete("/alerts")
def clear_alerts():
    """Clear all stored alerts"""
    global alerts_database
    count = len(alerts_database)
    alerts_database = []
    
    return {"message": f"Cleared {count} alerts from database"}