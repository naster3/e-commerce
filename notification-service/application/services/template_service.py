import logging
from typing import Dict, Any, Optional
from jinja2 import Environment, FileSystemLoader, TemplateNotFound
import os

from domain.entities.template import Template
from domain.repositories.template_repo import TemplateRepository
from domain.value_objects.channel import Channel
from domain.value_objects.locale import Locale


class TemplateService:
    """
    Service for managing and rendering notification templates.
    Supports Jinja2 templates with variable interpolation.
    """
    
    def __init__(self, template_repo: TemplateRepository, template_dir: str = "templates"):
        self.template_repo = template_repo
        self.template_dir = template_dir
        self.logger = logging.getLogger(__name__)
        
        # Initialize Jinja2 environment
        self.jinja_env = Environment(
            loader=FileSystemLoader(template_dir),
            autoescape=True,
            trim_blocks=True,
            lstrip_blocks=True
        )
        
        # Add custom filters
        self.jinja_env.filters['currency'] = self._format_currency
        self.jinja_env.filters['date'] = self._format_date
    
    def render_template(
        self,
        event_name: str,
        channel: Channel,
        locale: Locale,
        variables: Dict[str, Any]
    ) -> Dict[str, str]:
        """
        Render a template with given variables.
        Returns dict with 'subject', 'body_html', 'body_text' keys.
        """
        try:
            # Try to find template in database
            template = self.template_repo.find_by_event_and_channel(
                event_name=event_name,
                channel=channel,
                locale=locale
            )
            
            if template and template.is_active:
                return self._render_from_entity(template, variables)
            
            # Fallback to file-based templates
            return self._render_from_file(event_name, channel, locale, variables)
            
        except Exception as e:
            self.logger.error(f"Failed to render template: {e}")
            return self._get_default_template(event_name, channel, variables)
    
    def _render_from_entity(self, template: Template, variables: Dict[str, Any]) -> Dict[str, str]:
        """Render template from database entity"""
        result = {}
        
        if template.subject:
            result['subject'] = self._render_string(template.subject, variables)
        
        if template.body_html:
            result['body_html'] = self._render_string(template.body_html, variables)
        
        if template.body_text:
            result['body_text'] = self._render_string(template.body_text, variables)
        
        return result
    
    def _render_from_file(
        self,
        event_name: str,
        channel: Channel,
        locale: Locale,
        variables: Dict[str, Any]
    ) -> Dict[str, str]:
        """Render template from file system"""
        result = {}
        
        # Try locale-specific template first, then fallback to generic
        locales_to_try = [locale.value, locale.language_code, 'en']
        
        for loc in locales_to_try:
            try:
                if channel == Channel.EMAIL:
                    # Try HTML template
                    html_path = f"email/{event_name}.{loc}.html"
                    html_template = self.jinja_env.get_template(html_path)
                    result['body_html'] = html_template.render(**variables)
                    
                    # Try text fallback
                    try:
                        text_path = f"email/{event_name}.{loc}.txt"
                        text_template = self.jinja_env.get_template(text_path)
                        result['body_text'] = text_template.render(**variables)
                    except TemplateNotFound:
                        result['body_text'] = self._html_to_text(result['body_html'])
                    
                    # Extract subject from HTML title or use default
                    result['subject'] = variables.get('subject', f"Notification: {event_name}")
                    
                    return result
                    
                elif channel == Channel.SMS:
                    # SMS template
                    sms_path = f"sms/{event_name}.{loc}.txt"
                    sms_template = self.jinja_env.get_template(sms_path)
                    result['body_text'] = sms_template.render(**variables)
                    
                    return result
                    
            except TemplateNotFound:
                continue
        
        # If no template found, return default
        raise TemplateNotFound(f"Template not found for {event_name}/{channel.value}/{locale.value}")
    
    def _render_string(self, template_string: str, variables: Dict[str, Any]) -> str:
        """Render a template string with Jinja2"""
        template = self.jinja_env.from_string(template_string)
        return template.render(**variables)
    
    def _get_default_template(
        self,
        event_name: str,
        channel: Channel,
        variables: Dict[str, Any]
    ) -> Dict[str, str]:
        """Get default template when no template is found"""
        if channel == Channel.EMAIL:
            return {
                'subject': f"Notification: {event_name}",
                'body_html': f"<p>Event: {event_name}</p><pre>{variables}</pre>",
                'body_text': f"Event: {event_name}\n\n{str(variables)}"
            }
        elif channel == Channel.SMS:
            return {
                'body_text': f"Notification: {event_name}"
            }
        
        return {'body_text': 'Notification'}
    
    def _html_to_text(self, html: str) -> str:
        """Simple HTML to text conversion"""
        import re
        # Remove HTML tags
        text = re.sub('<[^<]+?>', '', html)
        # Decode HTML entities
        text = text.replace('&nbsp;', ' ')
        text = text.replace('&amp;', '&')
        text = text.replace('&lt;', '<')
        text = text.replace('&gt;', '>')
        return text.strip()
    
    def _format_currency(self, value: float, currency: str = 'USD') -> str:
        """Format currency for templates"""
        symbols = {
            'USD': '$',
            'EUR': 'â‚¬',
            'GBP': 'Â£',
            'DOP': 'RD$'
        }
        symbol = symbols.get(currency, currency)
        return f"{symbol}{value:,.2f}"
    
    def _format_date(self, value: Any) -> str:
        """Format date for templates"""
        from datetime import datetime
        if isinstance(value, str):
            try:
                value = datetime.fromisoformat(value.replace('Z', '+00:00'))
            except:
                return value
        
        if isinstance(value, datetime):
            return value.strftime('%B %d, %Y')
        
        return str(value)
    
    def create_template(self, template: Template) -> Template:
        """Create a new template"""
        return self.template_repo.save(template)
    
    def update_template(self, template: Template) -> Template:
        """Update an existing template"""
        return self.template_repo.save(template)
    
    def get_template(self, template_id: str) -> Optional[Template]:
        """Get a template by ID"""
        return self.template_repo.find_by_id(template_id)
    
    def list_templates(
        self,
        channel: Optional[Channel] = None,
        locale: Optional[Locale] = None,
        event_name: Optional[str] = None
    ) -> list:
        """List templates with filters"""
        return self.template_repo.find_all(
            channel=channel,
            locale=locale,
            event_name=event_name
        )

