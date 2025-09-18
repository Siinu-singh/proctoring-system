import numpy as np
import time
from datetime import datetime

try:
    import librosa
    LIBROSA_AVAILABLE = True
except ImportError:
    LIBROSA_AVAILABLE = False
    print("⚠️  Librosa not available - audio detection disabled")

class AudioDetector:
    def __init__(self):
        self.sample_rate = 16000
        self.silence_threshold = 0.01
        self.voice_threshold = 0.05
        self.background_noise_threshold = 0.03
        self.last_audio_time = time.time()
        
    def detect_audio_events(self, audio_data):
        """
        Detect various audio events for proctoring
        """
        events = []
        
        if not LIBROSA_AVAILABLE:
            return events
        
        try:
            # Convert audio data to numpy array if needed
            if isinstance(audio_data, bytes):
                audio_array = np.frombuffer(audio_data, dtype=np.float32)
            else:
                audio_array = np.array(audio_data, dtype=np.float32)
            
            # Normalize audio
            if len(audio_array) > 0:
                audio_array = audio_array / np.max(np.abs(audio_array))
            
            # Calculate audio features
            rms_energy = np.sqrt(np.mean(audio_array**2))
            zero_crossing_rate = self._calculate_zcr(audio_array)
            spectral_features = self._analyze_spectrum(audio_array)
            
            # Detect different types of audio events
            
            # 1. Background voices detection
            if self._detect_background_voices(rms_energy, zero_crossing_rate, spectral_features):
                events.append({
                    'type': 'background_voice',
                    'description': 'Background voices detected',
                    'confidence': min(rms_energy * 10, 1.0),
                    'timestamp': datetime.now().isoformat()
                })
            
            # 2. Phone ringing or notification sounds
            if self._detect_phone_sounds(spectral_features):
                events.append({
                    'type': 'phone_sound',
                    'description': 'Phone or notification sound detected',
                    'confidence': 0.7,
                    'timestamp': datetime.now().isoformat()
                })
            
            # 3. Typing or clicking sounds
            if self._detect_typing_sounds(audio_array, zero_crossing_rate):
                events.append({
                    'type': 'typing_sound',
                    'description': 'Typing or clicking sounds detected',
                    'confidence': 0.6,
                    'timestamp': datetime.now().isoformat()
                })
            
            # 4. Paper rustling
            if self._detect_paper_sounds(spectral_features, zero_crossing_rate):
                events.append({
                    'type': 'paper_rustling',
                    'description': 'Paper rustling detected',
                    'confidence': 0.5,
                    'timestamp': datetime.now().isoformat()
                })
            
        except Exception as e:
            print(f"Audio detection error: {e}")
        
        return events
    
    def _calculate_zcr(self, audio_array):
        """Calculate Zero Crossing Rate"""
        if len(audio_array) < 2:
            return 0
        
        zero_crossings = np.where(np.diff(np.signbit(audio_array)))[0]
        return len(zero_crossings) / len(audio_array)
    
    def _analyze_spectrum(self, audio_array):
        """Analyze frequency spectrum"""
        if len(audio_array) < 512:
            return {'dominant_freq': 0, 'spectral_centroid': 0, 'spectral_rolloff': 0}
        
        try:
            # FFT analysis
            fft = np.fft.fft(audio_array)
            magnitude = np.abs(fft)
            freqs = np.fft.fftfreq(len(audio_array), 1/self.sample_rate)
            
            # Find dominant frequency
            dominant_freq_idx = np.argmax(magnitude[:len(magnitude)//2])
            dominant_freq = abs(freqs[dominant_freq_idx])
            
            # Calculate spectral centroid (brightness)
            spectral_centroid = np.sum(freqs[:len(freqs)//2] * magnitude[:len(magnitude)//2]) / np.sum(magnitude[:len(magnitude)//2])
            
            # Calculate spectral rolloff
            cumsum = np.cumsum(magnitude[:len(magnitude)//2])
            rolloff_idx = np.where(cumsum >= 0.85 * cumsum[-1])[0]
            spectral_rolloff = freqs[rolloff_idx[0]] if len(rolloff_idx) > 0 else 0
            
            return {
                'dominant_freq': dominant_freq,
                'spectral_centroid': abs(spectral_centroid),
                'spectral_rolloff': abs(spectral_rolloff)
            }
        except:
            return {'dominant_freq': 0, 'spectral_centroid': 0, 'spectral_rolloff': 0}
    
    def _detect_background_voices(self, rms_energy, zcr, spectral_features):
        """Detect background human voices"""
        # Human voice characteristics: 
        # - Frequency range: 85-255 Hz (fundamental), harmonics up to 4kHz
        # - Moderate zero crossing rate
        # - Sufficient energy
        
        voice_freq_range = 80 <= spectral_features['dominant_freq'] <= 4000
        moderate_zcr = 0.02 <= zcr <= 0.15
        sufficient_energy = rms_energy > self.voice_threshold
        
        return voice_freq_range and moderate_zcr and sufficient_energy
    
    def _detect_phone_sounds(self, spectral_features):
        """Detect phone ringtones or notification sounds"""
        # Phone sounds often have:
        # - Higher frequencies (1kHz - 8kHz)
        # - Repetitive patterns
        # - Sharp spectral peaks
        
        phone_freq_range = 1000 <= spectral_features['dominant_freq'] <= 8000
        high_spectral_centroid = spectral_features['spectral_centroid'] > 2000
        
        return phone_freq_range and high_spectral_centroid
    
    def _detect_typing_sounds(self, audio_array, zcr):
        """Detect keyboard typing or mouse clicking"""
        # Typing sounds characteristics:
        # - High zero crossing rate (sharp transients)
        # - Short duration bursts
        # - High frequency content
        
        high_zcr = zcr > 0.2
        short_bursts = len(audio_array) < self.sample_rate * 0.5  # Less than 0.5 seconds
        
        return high_zcr and short_bursts
    
    def _detect_paper_sounds(self, spectral_features, zcr):
        """Detect paper rustling or page turning"""
        # Paper sounds characteristics:
        # - Broad frequency spectrum
        # - High zero crossing rate
        # - Medium to high frequency content
        
        broad_spectrum = spectral_features['spectral_rolloff'] > 3000
        high_zcr = zcr > 0.15
        medium_freq = 500 <= spectral_features['dominant_freq'] <= 5000
        
        return broad_spectrum and high_zcr and medium_freq