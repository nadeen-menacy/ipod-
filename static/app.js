// iPod Mood Mirror - Web Interface JavaScript

// WebSocket connection
const socket = io();

// State
let currentMood = null;
let isPlaying = false;
let seekTimeout = null;  // For debouncing seek

// Initialize on page load
document.addEventListener('DOMContentLoaded', () => {
    initializeControls();
    fetchStatus();
});

// ========== WebSocket Events ==========

socket.on('connect', () => {
    console.log('Connected to server');
    updateConnectionStatus(true);
});

socket.on('disconnect', () => {
    console.log('Disconnected from server');
    updateConnectionStatus(false);
});

socket.on('status_update', (data) => {
    console.log('Status update:', data);
    updateUI(data);
});

// ========== Initialize Controls ==========

function initializeControls() {
    // Mood buttons
    document.querySelectorAll('.mood-btn').forEach(btn => {
        btn.addEventListener('click', () => {
            const mood = btn.dataset.mood;
            changeMood(mood);
        });
    });

    // Playback controls
    document.getElementById('prev-btn').addEventListener('click', previousTrack);
    document.getElementById('play-pause-btn').addEventListener('click', togglePlayback);
    document.getElementById('next-btn').addEventListener('click', nextTrack);
    document.getElementById('shuffle-btn').addEventListener('click', shufflePlaylist);

    // Volume controls
    document.getElementById('volume-up').addEventListener('click', () => adjustVolume(1));
    document.getElementById('volume-down').addEventListener('click', () => adjustVolume(-1));
    
    const volumeSlider = document.getElementById('volume-slider');
    volumeSlider.addEventListener('input', (e) => {
        setVolume(parseInt(e.target.value));
    });
    
    // Progress slider (seek) - with debouncing
    const progressSlider = document.getElementById('progress-slider');
    window.isSeeking = false;
    
    progressSlider.addEventListener('mousedown', () => {
        window.isSeeking = true;
    });
    
    progressSlider.addEventListener('mouseup', (e) => {
        window.isSeeking = false;
        seekToPosition(parseInt(e.target.value));
    });
    
    progressSlider.addEventListener('touchend', (e) => {
        window.isSeeking = false;
        seekToPosition(parseInt(e.target.value));
    });
}

// ========== API Calls ==========

async function fetchStatus() {
    try {
        const response = await fetch('/api/status');
        const data = await response.json();
        updateUI(data);
    } catch (error) {
        console.error('Error fetching status:', error);
    }
}

async function changeMood(mood) {
    try {
        const response = await fetch(`/api/mood/${mood}`, {
            method: 'POST'
        });
        const data = await response.json();
        
        if (data.success) {
            console.log(`Mood changed to: ${mood}`);
        }
    } catch (error) {
        console.error('Error changing mood:', error);
    }
}

async function adjustVolume(direction) {
    try {
        const endpoint = direction > 0 ? '/api/volume/up' : '/api/volume/down';
        const response = await fetch(endpoint, {
            method: 'POST'
        });
        const data = await response.json();
        
        if (data.success) {
            document.getElementById('volume-slider').value = data.volume;
            document.getElementById('current-volume').textContent = `${data.volume}%`;
        }
    } catch (error) {
        console.error('Error adjusting volume:', error);
    }
}

async function setVolume(volume) {
    try {
        const response = await fetch('/api/volume', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ volume })
        });
        const data = await response.json();
    } catch (error) {
        console.error('Error setting volume:', error);
    }
}

async function nextTrack() {
    try {
        const response = await fetch('/api/track/next', {
            method: 'POST'
        });
        const data = await response.json();
    } catch (error) {
        console.error('Error skipping track:', error);
    }
}

async function previousTrack() {
    try {
        const response = await fetch('/api/track/previous', {
            method: 'POST'
        });
        const data = await response.json();
    } catch (error) {
        console.error('Error going to previous track:', error);
    }
}

async function togglePlayback() {
    try {
        const response = await fetch('/api/playback/toggle', {
            method: 'POST'
        });
        const data = await response.json();
        
        if (data.success) {
            isPlaying = data.is_playing;
            updatePlayPauseButton(isPlaying);
        }
    } catch (error) {
        console.error('Error toggling playback:', error);
    }
}

async function shufflePlaylist() {
    try {
        const response = await fetch('/api/shuffle', {
            method: 'POST'
        });
        const data = await response.json();
        
        if (data.success) {
            console.log('Playlist shuffled');
        }
    } catch (error) {
        console.error('Error shuffling:', error);
    }
}

async function seekToPosition(position) {
    try {
        const response = await fetch('/api/seek', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify({ position })
        });
        const data = await response.json();
    } catch (error) {
        console.error('Error seeking:', error);
    }
}

// ========== UI Updates ==========

function updateUI(data) {
    // Update mood
    if (data.mood) {
        currentMood = data.mood;
        updateMoodButtons(data.mood);
        document.getElementById('current-mood').textContent = 
            data.mood.charAt(0).toUpperCase() + data.mood.slice(1);
    }

    // Update track
    if (data.track) {
        const trackDisplay = data.total_tracks > 0 
            ? `${data.track} (${data.track_index}/${data.total_tracks})`
            : data.track;
        document.getElementById('current-track').textContent = trackDisplay;
    } else {
        document.getElementById('current-track').textContent = '—';
    }

    // Update volume
    if (data.volume !== undefined) {
        document.getElementById('current-volume').textContent = `${data.volume}%`;
        document.getElementById('volume-slider').value = data.volume;
    }

    // Update playback status
    if (data.is_playing !== undefined) {
        isPlaying = data.is_playing;
        updatePlayPauseButton(data.is_playing);
    }
    
    // Update progress
    if (data.position !== undefined && data.duration !== undefined) {
        updateProgress(data.position, data.duration);
    }
}

function updateMoodButtons(activeMood) {
    document.querySelectorAll('.mood-btn').forEach(btn => {
        if (btn.dataset.mood === activeMood) {
            btn.classList.add('active');
        } else {
            btn.classList.remove('active');
        }
    });
}

function updatePlayPauseButton(playing) {
    const icon = document.getElementById('play-pause-icon');
    icon.textContent = playing ? '⏸' : '▶';
}

function updateConnectionStatus(connected) {
    const indicator = document.getElementById('connection-indicator');
    const text = document.getElementById('connection-text');
    
    if (connected) {
        indicator.classList.add('connected');
        indicator.classList.remove('disconnected');
        text.textContent = 'Connected';
    } else {
        indicator.classList.add('disconnected');
        indicator.classList.remove('connected');
        text.textContent = 'Disconnected';
    }
}

function updateProgress(position, duration) {
    // Update time displays
    document.getElementById('time-current').textContent = formatTime(position);
    document.getElementById('time-total').textContent = formatTime(duration);
    
    // Update slider only if user is not currently seeking
    if (!window.isSeeking) {
        const percentage = duration > 0 ? (position / duration) * 100 : 0;
        document.getElementById('progress-slider').value = percentage;
    }
}

function formatTime(seconds) {
    if (!seconds || seconds < 0) return '0:00';
    const mins = Math.floor(seconds / 60);
    const secs = Math.floor(seconds % 60);
    return `${mins}:${secs.toString().padStart(2, '0')}`;
}

// ========== Keyboard Shortcuts ==========

document.addEventListener('keydown', (e) => {
    // Space: Play/Pause
    if (e.code === 'Space') {
        e.preventDefault();
        togglePlayback();
    }
    
    // Arrow keys: Volume and track control
    if (e.code === 'ArrowUp') {
        e.preventDefault();
        adjustVolume(1);
    }
    if (e.code === 'ArrowDown') {
        e.preventDefault();
        adjustVolume(-1);
    }
    if (e.code === 'ArrowRight') {
        e.preventDefault();
        nextTrack();
    }
    if (e.code === 'ArrowLeft') {
        e.preventDefault();
        previousTrack();
    }
    
    // Number keys: Mood selection
    if (e.code === 'Digit1') changeMood('jazz');
    if (e.code === 'Digit2') changeMood('chill');
    if (e.code === 'Digit3') changeMood('house');
    if (e.code === 'Digit4') changeMood('arabic');
});
