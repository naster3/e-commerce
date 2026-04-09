import logging
from typing import Optional, List
from datetime import time

from domain.entities.user_preference import UserPreference
from domain.repositories.preference_repo import PreferenceRepository
from domain.value_objects.channel import Channel
from domain.value_objects.locale import Locale


class PreferenceService:
    """
    Service for managing user notification preferences.
    Handles opt-in/opt-out, quiet hours, and channel preferences.
    """
    
    def __init__(self, preference_repo: PreferenceRepository):
        self.preference_repo = preference_repo
        self.logger = logging.getLogger(__name__)
    
    def get_user_preferences(self, user_id: str) -> UserPreference:
        """
        Get user preferences, creating defaults if not found.
        """
        preferences = self.preference_repo.find_by_user_id(user_id)
        
        if not preferences:
            # Create default preferences
            preferences = UserPreference(
                user_id=user_id,
                enabled_channels=[Channel.EMAIL, Channel.SMS],
                disabled_events=[],
                locale=Locale.EN
            )
            preferences = self.preference_repo.save(preferences)
        
        return preferences
    
    def update_preferences(self, preferences: UserPreference) -> UserPreference:
        """Update user preferences"""
        return self.preference_repo.save(preferences)
    
    def enable_channel(self, user_id: str, channel: Channel) -> UserPreference:
        """Enable a notification channel for user"""
        preferences = self.get_user_preferences(user_id)
        
        if channel not in preferences.enabled_channels:
            preferences.enabled_channels.append(channel)
            preferences = self.preference_repo.save(preferences)
        
        return preferences
    
    def disable_channel(self, user_id: str, channel: Channel) -> UserPreference:
        """Disable a notification channel for user"""
        preferences = self.get_user_preferences(user_id)
        
        if channel in preferences.enabled_channels:
            preferences.enabled_channels.remove(channel)
            preferences = self.preference_repo.save(preferences)
        
        return preferences
    
    def disable_event(self, user_id: str, event_name: str) -> UserPreference:
        """Disable notifications for a specific event"""
        preferences = self.get_user_preferences(user_id)
        
        if event_name not in preferences.disabled_events:
            preferences.disabled_events.append(event_name)
            preferences = self.preference_repo.save(preferences)
        
        return preferences
    
    def enable_event(self, user_id: str, event_name: str) -> UserPreference:
        """Enable notifications for a specific event"""
        preferences = self.get_user_preferences(user_id)
        
        if event_name in preferences.disabled_events:
            preferences.disabled_events.remove(event_name)
            preferences = self.preference_repo.save(preferences)
        
        return preferences
    
    def set_quiet_hours(
        self,
        user_id: str,
        start_time: Optional[time],
        end_time: Optional[time]
    ) -> UserPreference:
        """Set quiet hours for user"""
        preferences = self.get_user_preferences(user_id)
        preferences.quiet_hours_start = start_time
        preferences.quiet_hours_end = end_time
        
        return self.preference_repo.save(preferences)
    
    def set_locale(self, user_id: str, locale: Locale) -> UserPreference:
        """Set user's preferred locale"""
        preferences = self.get_user_preferences(user_id)
        preferences.locale = locale
        
        return self.preference_repo.save(preferences)
    
    def should_send_notification(
        self,
        user_id: str,
        channel: Channel,
        event_name: str,
        current_time: Optional[time] = None
    ) -> bool:
        """
        Check if a notification should be sent based on user preferences.
        Returns True if notification should be sent, False otherwise.
        """
        preferences = self.get_user_preferences(user_id)
        
        # Check if channel is enabled
        if not preferences.is_channel_enabled(channel):
            self.logger.info(f"Channel {channel} disabled for user {user_id}")
            return False
        
        # Check if event is enabled
        if not preferences.is_event_enabled(event_name):
            self.logger.info(f"Event {event_name} disabled for user {user_id}")
            return False
        
        # Check quiet hours
        if current_time and preferences.is_quiet_hours(current_time):
            self.logger.info(f"User {user_id} is in quiet hours")
            return False
        
        return True
    
    def get_enabled_channels(
        self,
        user_id: str,
        requested_channels: List[Channel]
    ) -> List[Channel]:
        """
        Filter requested channels based on user preferences.
        Returns only channels that are enabled for the user.
        """
        preferences = self.get_user_preferences(user_id)
        
        enabled = [
            channel for channel in requested_channels
            if preferences.is_channel_enabled(channel)
        ]
        
        return enabled

