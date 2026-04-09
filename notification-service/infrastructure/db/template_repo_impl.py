from datetime import datetime
from typing import Any, List, Optional, cast as t_cast

from domain.entities.template import Template
from domain.repositories.template_repo import TemplateRepository
from domain.value_objects.channel import Channel
from domain.value_objects.locale import Locale
from infrastructure.db.models import TemplateModel
from infrastructure.db.database import db


class SQLAlchemyTemplateRepository(TemplateRepository):
    """Concrete implementation of TemplateRepository using SQLAlchemy"""
    
    def _to_model(self, template: Template) -> TemplateModel:
        """Convert domain entity to SQLAlchemy model"""
        return TemplateModel(
            id=template.id,
            name=template.name,
            description=template.description,
            channel=template.channel.value,
            locale=template.locale.value,
            event_name=template.event_name,
            subject=template.subject,
            body_html=template.body_html,
            body_text=template.body_text,
            variables=template.variables,
            example_data=template.example_data,
            is_active=template.is_active,
            version=template.version,
            created_at=template.created_at,
            updated_at=template.updated_at,
            created_by=template.created_by,
        )
    
    def _to_entity(self, model: TemplateModel) -> Template:
        """Convert SQLAlchemy model to domain entity"""
        variables_raw = t_cast(Optional[list[str]], model.variables)
        example_data_raw = t_cast(Optional[dict[str, Any]], model.example_data)

        return Template(
            id=t_cast(str, model.id),
            name=t_cast(str, model.name),
            description=t_cast(Optional[str], model.description),
            channel=Channel.from_string(t_cast(str, model.channel)),
            locale=Locale.from_string(t_cast(Optional[str], model.locale) or "en"),
            event_name=t_cast(str, model.event_name),
            subject=t_cast(Optional[str], model.subject),
            body_html=t_cast(Optional[str], model.body_html),
            body_text=t_cast(str, model.body_text),
            variables=variables_raw or [],
            example_data=example_data_raw or {},
            is_active=bool(t_cast(bool, model.is_active)),
            version=t_cast(int, model.version),
            created_at=t_cast(datetime, model.created_at),
            updated_at=t_cast(datetime, model.updated_at),
            created_by=t_cast(Optional[str], model.created_by),
        )
    
    def save(self, template: Template) -> Template:
        """Save or update a template"""
        with db.get_session() as session:
            existing = session.query(TemplateModel).filter_by(id=template.id).first()
            
            if existing:
                # Update existing
                for key, value in self._to_model(template).__dict__.items():
                    if not key.startswith('_'):
                        setattr(existing, key, value)
                session.flush()
                return self._to_entity(existing)
            else:
                # Create new
                model = self._to_model(template)
                session.add(model)
                session.flush()
                return self._to_entity(model)
    
    def find_by_id(self, template_id: str) -> Optional[Template]:
        """Find template by ID"""
        with db.get_session() as session:
            model = session.query(TemplateModel).filter_by(id=template_id).first()
            return self._to_entity(model) if model else None
    
    def find_by_event_and_channel(
        self,
        event_name: str,
        channel: Channel,
        locale: Locale = Locale.EN
    ) -> Optional[Template]:
        """Find template by event name, channel and locale"""
        with db.get_session() as session:
            # Try exact match first
            model = session.query(TemplateModel).filter_by(
                event_name=event_name,
                channel=channel.value,
                locale=locale.value,
                is_active=True
            ).first()
            
            if model:
                return self._to_entity(model)
            
            # Try with language code only
            model = session.query(TemplateModel).filter_by(
                event_name=event_name,
                channel=channel.value,
                locale=locale.language_code,
                is_active=True
            ).first()
            
            if model:
                return self._to_entity(model)
            
            # Try with 'en' fallback
            model = session.query(TemplateModel).filter_by(
                event_name=event_name,
                channel=channel.value,
                locale='en',
                is_active=True
            ).first()
            
            return self._to_entity(model) if model else None
    
    def find_all(
        self,
        channel: Optional[Channel] = None,
        locale: Optional[Locale] = None,
        event_name: Optional[str] = None,
        is_active: Optional[bool] = None
    ) -> List[Template]:
        """Find all templates with optional filters"""
        with db.get_session() as session:
            query = session.query(TemplateModel)
            
            if channel:
                query = query.filter(TemplateModel.channel == channel.value)
            if locale:
                query = query.filter(TemplateModel.locale == locale.value)
            if event_name:
                query = query.filter(TemplateModel.event_name == event_name)
            if is_active is not None:
                query = query.filter(TemplateModel.is_active == is_active)
            
            query = query.order_by(TemplateModel.created_at.desc())
            
            return [self._to_entity(model) for model in query.all()]
    
    def delete(self, template_id: str) -> bool:
        """Delete a template"""
        with db.get_session() as session:
            model = session.query(TemplateModel).filter_by(id=template_id).first()
            
            if model:
                session.delete(model)
                return True
            
            return False


