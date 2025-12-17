"""
Audio playback system for iPod Mood Mirror
Handles MP3 playlists with shuffle and volume control
"""

import os
import random
import pygame
import time
from mutagen.mp3 import MP3
from src import config


class AudioPlayer:
    """Manages music playback with playlist support"""
    
    def __init__(self):
        # Initialize pygame mixer
        pygame.mixer.init(frequency=config.AUDIO_SAMPLE_RATE)
        
        self.current_mood = None
        self.current_playlist = []
        self.current_track_index = 0
        self.volume = config.DEFAULT_VOLUME
        self.is_playing = False
        self.track_start_time = 0
        self.pause_time = 0
        self.current_duration = 0
        
        # Set initial volume
        pygame.mixer.music.set_volume(self.volume)
        
        # Setup end of track event
        pygame.mixer.music.set_endevent(pygame.USEREVENT + 1)
        
        print("✅ Audio player initialized")
    
    def load_playlist(self, mood_key):
        """
        Load playlist for a specific mood
        
        Args:
            mood_key (str): Mood identifier (e.g., 'jazz', 'chill')
        
        Returns:
            bool: True if playlist loaded successfully
        """
        if mood_key not in config.MOODS:
            print(f"❌ Invalid mood: {mood_key}")
            return False
        
        mood_data = config.MOODS[mood_key]
        playlist_folder = mood_data['playlist_folder']
        
        # Get all MP3 files from the playlist folder
        self.current_playlist = self._scan_music_folder(playlist_folder)
        
        if not self.current_playlist:
            print(f"⚠️  No MP3 files found in {playlist_folder}")
            return False
        
        self.current_mood = mood_key
        self.current_track_index = 0
        
        # Shuffle if enabled
        if config.SHUFFLE_ON_START:
            random.shuffle(self.current_playlist)
            print(f"🔀 Playlist shuffled ({len(self.current_playlist)} tracks)")
        
        print(f"✅ Loaded {mood_data['name']} playlist: {len(self.current_playlist)} tracks")
        return True
    
    def _scan_music_folder(self, folder_path):
        """
        Scan folder for MP3 files
        
        Args:
            folder_path (str): Path to music folder
        
        Returns:
            list: List of full paths to MP3 files
        """
        playlist = []
        
        if not os.path.exists(folder_path):
            print(f"⚠️  Folder does not exist: {folder_path}")
            return playlist
        
        for filename in os.listdir(folder_path):
            if filename.lower().endswith('.mp3'):
                full_path = os.path.join(folder_path, filename)
                playlist.append(full_path)
        
        return sorted(playlist)
    
    def play(self):
        """Start playing the current track"""
        if not self.current_playlist:
            print("❌ No playlist loaded")
            return False
        
        track_path = self.current_playlist[self.current_track_index]
        track_name = os.path.basename(track_path)
        
        try:
            # Get track duration using mutagen
            audio = MP3(track_path)
            self.current_duration = audio.info.length
            
            pygame.mixer.music.load(track_path)
            pygame.mixer.music.play()
            self.is_playing = True
            self.track_start_time = time.time()
            print(f"▶️  Playing: {track_name} ({self._format_duration(self.current_duration)})")
            return True
        except Exception as e:
            print(f"❌ Error playing {track_name}: {e}")
            self.current_duration = 0
            return False
    
    def _format_duration(self, seconds):
        """Format duration in MM:SS"""
        mins = int(seconds // 60)
        secs = int(seconds % 60)
        return f"{mins}:{secs:02d}"
    
    def stop(self):
        """Stop playback"""
        pygame.mixer.music.stop()
        self.is_playing = False
        print("⏹️  Playback stopped")
    
    def pause(self):
        """Pause playback"""
        pygame.mixer.music.pause()
        self.is_playing = False
        self.pause_time = time.time()
        print("⏸️  Playback paused")
    
    def unpause(self):
        """Resume playback"""
        pygame.mixer.music.unpause()
        self.is_playing = True
        # Adjust start time to account for pause
        if self.pause_time > 0:
            pause_duration = time.time() - self.pause_time
            self.track_start_time += pause_duration
            self.pause_time = 0
        print("▶️  Playback resumed")
    
    def next_track(self):
        """Skip to next track in playlist"""
        if not self.current_playlist:
            return False
        
        self.current_track_index += 1
        
        # Loop back to start if at end
        if self.current_track_index >= len(self.current_playlist):
            if config.CONTINUOUS_PLAYBACK:
                self.current_track_index = 0
                print("🔁 Playlist looping")
            else:
                print("⏹️  Playlist ended")
                self.stop()
                return False
        
        return self.play()
    
    def previous_track(self):
        """Go to previous track in playlist"""
        if not self.current_playlist:
            return False
        
        self.current_track_index -= 1
        
        # Loop to end if at start
        if self.current_track_index < 0:
            self.current_track_index = len(self.current_playlist) - 1
        
        return self.play()
    
    def set_volume(self, volume):
        """
        Set playback volume
        
        Args:
            volume (float): Volume level from 0.0 to 1.0
        """
        self.volume = max(0.0, min(1.0, volume))
        pygame.mixer.music.set_volume(self.volume)
        print(f"🔊 Volume: {int(self.volume * 100)}%")
    
    def adjust_volume(self, direction):
        """
        Adjust volume by step amount
        
        Args:
            direction (int): 1 to increase, -1 to decrease
        """
        new_volume = self.volume + (direction * config.VOLUME_STEP)
        self.set_volume(new_volume)
    
    def get_current_track_info(self):
        """
        Get information about the currently playing track
        
        Returns:
            dict: Track information or None
        """
        if not self.current_playlist or self.current_track_index >= len(self.current_playlist):
            return None
        
        track_path = self.current_playlist[self.current_track_index]
        return {
            'filename': os.path.basename(track_path),
            'path': track_path,
            'index': self.current_track_index + 1,
            'total': len(self.current_playlist),
            'mood': self.current_mood
        }
    
    def shuffle_playlist(self):
        """Shuffle the current playlist and restart from beginning"""
        if not self.current_playlist:
            return False
        
        random.shuffle(self.current_playlist)
        self.current_track_index = 0
        print(f"🔀 Playlist shuffled ({len(self.current_playlist)} tracks)")
        
        # Restart with first track
        self.play()
        return True
    
    def get_position(self):
        """
        Get current playback position and duration
        
        Returns:
            tuple: (position_seconds, duration_seconds)
        """
        try:
            if self.is_playing and self.track_start_time > 0:
                # Calculate elapsed time since track started
                elapsed = time.time() - self.track_start_time
                # Clamp to duration
                position = min(elapsed, self.current_duration)
                return (position, self.current_duration)
            elif self.pause_time > 0:
                # If paused, calculate position at pause time
                elapsed = self.pause_time - self.track_start_time
                position = min(elapsed, self.current_duration)
                return (position, self.current_duration)
            return (0, self.current_duration)
        except:
            return (0, 0)
    
    def seek(self, position_percent):
        """
        Seek to a position in the current track
        
        Args:
            position_percent (float): Position as percentage (0-100)
        """
        try:
            if not self.current_playlist or self.current_duration == 0:
                return
            
            # Calculate target position in seconds
            target_position = (position_percent / 100.0) * self.current_duration
            
            # Stop and reload track
            track_path = self.current_playlist[self.current_track_index]
            was_playing = self.is_playing
            
            pygame.mixer.music.load(track_path)
            pygame.mixer.music.play(start=target_position)
            
            # Update timing
            self.track_start_time = time.time() - target_position
            self.is_playing = was_playing
            
            if not was_playing:
                pygame.mixer.music.pause()
            
            print(f"⏩ Seeked to {self._format_duration(target_position)}")
        except Exception as e:
            print(f"⚠️  Seek error: {e}")
    
    def handle_track_end(self):
        """Handle when a track finishes playing"""
        if config.CONTINUOUS_PLAYBACK:
            self.next_track()
        else:
            self.stop()
    
    def cleanup(self):
        """Clean up audio resources"""
        self.stop()
        pygame.mixer.quit()
        print("✅ Audio player cleaned up")


# Singleton instance
_audio_player = None


def get_audio_player():
    """Get or create AudioPlayer singleton"""
    global _audio_player
    if _audio_player is None:
        _audio_player = AudioPlayer()
    return _audio_player


def cleanup():
    """Clean up audio resources"""
    if _audio_player:
        _audio_player.cleanup()
