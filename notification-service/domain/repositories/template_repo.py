from abc import ABC, abstractmethod
from typing import List, Optional

from domain.entities.template import Template
from domain.value_objects.channel import Channel
from domain.value_objects.locale import Locale


class TemplateRepository(ABC):
    """Abstract repository for Template entity"""
    
    @abstractmethod
    def save(self, template: Template) -> Template:
        """Save or update a template"""
        pass
    
    @abstractmethod
    def find_by_id(self, template_id: str) -> Optional[Template]:
        """Find template by ID"""
        pass
    
    @abstractmethod
    def find_by_event_and_channel(
        self,
        event_name: str,
        channel: Channel,
        locale: Locale = Locale.EN
    ) -> Optional[Template]:
        """Find template by event name, channel and locale"""
        pass
    
    @abstractmethod
    def find_all(
        self,
        channel: Optional[Channel] = None,
        locale: Optional[Locale] = None,
        event_name: Optional[str] = None,
        is_active: Optional[bool] = None
    ) -> List[Template]:
        """Find all templates with optional filters"""
        pass
    
    @abstractmethod
    def delete(self, template_id: str) -> bool:
        """Delete a template"""
        pass


