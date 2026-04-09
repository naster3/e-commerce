from abc import ABC, abstractmethod
from typing import Optional

from domain.entities.user_preference import UserPreference


class PreferenceRepository(ABC):
    """Abstract repository for UserPreference entity"""
    
    @abstractmethod
    def save(self, preference: UserPreference) -> UserPreference:
        """Save or update user preferences"""
        pass
    
    @abstractmethod
    def find_by_user_id(self, user_id: str) -> Optional[UserPreference]:
        """Find preferences by user ID"""
        pass
    
    @abstractmethod
    def delete(self, user_id: str) -> bool:
        """Delete user preferences"""
        pass


