"""Sound wave frequency lab: pitch, harmonics, beats, Doppler and loudness."""

import math
from dataclasses import dataclass

NOTE_NAMES = ["C", "C#", "D", "D#", "E", "F", "F#", "G", "G#", "A", "A#", "B"]
A4_HZ = 440.0


def speed_of_sound(temperature_c: float = 20.0) -> float:
    """Approximate speed of sound in air, m/s."""
    return 331.3 * math.sqrt(1.0 + temperature_c / 273.15)


def wavelength(frequency_hz: float, temperature_c: float = 20.0) -> float:
    if frequency_hz <= 0:
        raise ValueError("frequency must be positive")
    return speed_of_sound(temperature_c) / frequency_hz


def frequency_from_wavelength(wavelength_m: float, temperature_c: float = 20.0) -> float:
    if wavelength_m <= 0:
        raise ValueError("wavelength must be positive")
    return speed_of_sound(temperature_c) / wavelength_m


def midi_to_frequency(midi_note: int) -> float:
    return A4_HZ * 2.0 ** ((midi_note - 69) / 12.0)


def frequency_to_note(frequency_hz: float) -> tuple[str, int, float]:
    """Nearest musical note, its octave, and cents deviation."""
    if frequency_hz <= 0:
        raise ValueError("frequency must be positive")
    midi_float = 69 + 12 * math.log2(frequency_hz / A4_HZ)
    midi = round(midi_float)
    cents = 100.0 * (midi_float - midi)
    name = NOTE_NAMES[midi % 12]
    octave = midi // 12 - 1
    return name, octave, cents


@dataclass
class StringInstrument:
    length_m: float
    tension_n: float
    linear_density_kg_m: float  # mass per unit length

    @property
    def fundamental_hz(self) -> float:
        """f1 = (1/2L) * sqrt(T/mu) for a stretched string."""
        return (1.0 / (2.0 * self.length_m)) * math.sqrt(
            self.tension_n / self.linear_density_kg_m)

    def harmonic(self, n: int) -> float:
        if n < 1:
            raise ValueError("harmonic number starts at 1")
        return n * self.fundamental_hz

    def fret_length(self, semitones: int) -> float:
        """Speaking length after stopping the string semitones higher."""
        return self.length_m / 2.0 ** (semitones / 12.0)


def pipe_frequencies(length_m: float, open_ended: bool, count: int = 4,
                     temperature_c: float = 20.0) -> list[float]:
    """Resonances of an air column; closed pipes give odd harmonics only."""
    v = speed_of_sound(temperature_c)
    if open_ended:
        return [n * v / (2.0 * length_m) for n in range(1, count + 1)]
    return [(2 * n - 1) * v / (4.0 * length_m) for n in range(1, count + 1)]


def beat_frequency(f1: float, f2: float) -> float:
    """Audible pulsing rate when two close tones sound together."""
    return abs(f1 - f2)


def doppler(frequency_hz: float, source_speed: float, observer_speed: float = 0.0,
            temperature_c: float = 20.0) -> float:
    """Observed frequency; positive speeds mean moving towards each other."""
    v = speed_of_sound(temperature_c)
    if source_speed >= v:
        raise ValueError("source at/above sound speed: shock wave, not a tone")
    return frequency_hz * (v + observer_speed) / (v - source_speed)


def intensity_db(intensity_w_m2: float) -> float:
    """Sound level relative to the 1e-12 W/m^2 hearing threshold."""
    if intensity_w_m2 <= 0:
        raise ValueError("intensity must be positive")
    return 10.0 * math.log10(intensity_w_m2 / 1e-12)


def level_after_distance(level_db: float, from_m: float, to_m: float) -> float:
    """Inverse-square falloff: -6 dB per doubling of distance."""
    return level_db - 20.0 * math.log10(to_m / from_m)


def main() -> None:
    print("=== Sound Wave Frequency Lab ===")
    print(f"Speed of sound at 20 C: {speed_of_sound(20):.1f} m/s; "
          f"at 0 C: {speed_of_sound(0):.1f} m/s; at 35 C: {speed_of_sound(35):.1f} m/s")
    for freq in (50, 440, 1000, 5000, 15000):
        name, octave, cents = frequency_to_note(freq)
        print(f"  {freq:6d} Hz  wavelength={wavelength(freq):7.3f} m  "
              f"nearest note {name}{octave} ({cents:+.0f} cents)")
    print()
    guitar_a = StringInstrument(length_m=0.648, tension_n=62.0, linear_density_kg_m=0.0055)
    print(f"Guitar A string fundamental: {guitar_a.fundamental_hz:.1f} Hz")
    print("  harmonics:", ", ".join(f"{guitar_a.harmonic(n):.0f} Hz" for n in range(1, 6)))
    print(f"  12th-fret speaking length: {guitar_a.fret_length(12):.3f} m "
          f"(exactly half -> one octave)")
    print()
    print("0.50 m open pipe resonances:", [f"{f:.0f} Hz" for f in pipe_frequencies(0.5, True)])
    print("0.50 m closed pipe resonances:", [f"{f:.0f} Hz" for f in pipe_frequencies(0.5, False)])
    print()
    print(f"Beat between 440 Hz and 443 Hz tuning forks: {beat_frequency(440, 443):.0f} Hz")
    ambulance = doppler(800.0, source_speed=25.0)
    receding = doppler(800.0, source_speed=-25.0)
    print(f"800 Hz siren approaching at 25 m/s sounds like {ambulance:.0f} Hz; "
          f"receding, {receding:.0f} Hz")
    print()
    for label, intensity in (("whisper", 1e-10), ("conversation", 1e-6), ("traffic", 1e-4)):
        print(f"  {label:12s} intensity {intensity:.0e} W/m2 -> {intensity_db(intensity):.0f} dB")
    print(f"90 dB at 1 m becomes {level_after_distance(90, 1, 10):.1f} dB at 10 m")
    print(f"A 0.78 m wavelength tone is {frequency_from_wavelength(0.78):.0f} Hz")


if __name__ == "__main__":
    main()
