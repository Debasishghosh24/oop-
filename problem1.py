class SmartDevice:
    def __init__(self, name, brand, power_status=False, energy_consumption=0):
        self.name = name
        self.brand = brand
        self.power_status = power_status
        self.energy_consumption = energy_consumption

    def power_on(self):
        self.power_status = True
        print(f"{self.name} is now ON.")

    def power_off(self):
        self.power_status = False
        print(f"{self.name} is now OFF.")

    def get_energy_cost(self, hours=24):
        if not self.power_status:
            print(f"{self.name} is OFF. No energy consumption.")
            return 0
        kWh_consumed = (self.energy_consumption / 1000) * hours
        cost = kWh_consumed * 0.12
        return cost

    def __str__(self):
        status = "ON" if self.power_status else "OFF"
        return f"Device: {self.name} | Brand: {self.brand} | Status: {status} | Power: {self.energy_consumption}W"


class SmartLight(SmartDevice):
    def __init__(self, name, brand, brightness=50, color="white"):
        super().__init__(name, brand, power_status=False, energy_consumption=10)
        self.brightness = brightness
        self.color = color

    def power_on(self):
        super().power_on()
        print(f"  Brightness set to {self.brightness}%")
        print(f"  Color set to {self.color}")

    def power_off(self):
        super().power_off()
        print(f"  Light is dimming...")

    def set_brightness(self, level):
        if 0 <= level <= 100:
            self.brightness = level
            print(f"{self.name} brightness set to {level}%")
        else:
            print("Brightness must be between 0-100")

    def set_color(self, color):
        self.color = color
        print(f"{self.name} color changed to {color}")

    def __str__(self):
        parent_info = super().__str__()
        return f"{parent_info} | Brightness: {self.brightness}% | Color: {self.color}"


class SmartThermostat(SmartDevice):
    def __init__(self, name, brand, current_temp=72, mode="auto"):
        super().__init__(name, brand, power_status=False, energy_consumption=750)
        self.temperature = current_temp
        self.mode = mode

    def power_on(self):
        super().power_on()
        print(f"  Current temperature is {self.temperature}°F")
        print(f"  Mode set to {self.mode}")

    def power_off(self):
        super().power_off()
        print(f"  Heating/Cooling is shutting down...")

    def set_temperature(self, temp):
        self.temperature = temp
        print(f"{self.name} temperature set to {temp}°F")

    def set_mode(self, mode):
        if mode in ["heat", "cool", "auto"]:
            self.mode = mode
            print(f"{self.name} mode set to {mode}")
        else:
            print("Mode must be 'heat', 'cool', or 'auto'")


class SmartSpeaker(SmartDevice):
    def __init__(self, name, brand, volume=50, current_song=None):
        super().__init__(name, brand, power_status=False, energy_consumption=5)
        self.volume = volume
        self.current_song = current_song

    def power_on(self):
        super().power_on()
        print(f"  Volume set to {self.volume}%")
        print(f"  Playing: {self.current_song if self.current_song else 'No song playing'}")

    def power_off(self):
        super().power_off()
        print(f"  Speaker is stopping playback...")

    def set_volume(self, level):
        if 0 <= level <= 100:
            self.volume = level
            print(f"{self.name} volume set to {level}%")
        else:
            print("Volume must be between 0 and 100")

    def play_song(self, song_name):
        self.current_song = song_name
        self.power_status = True
        print(f"Now playing: {song_name} on {self.name}")

    def __str__(self):
        status = "ON" if self.power_status else "OFF"
        return (f"SmartSpeaker: {self.name} | Brand: {self.brand} | Status: {status} | "
                f"Volume: {self.volume}% | Playing: {self.current_song}")


# ---------------- DEMONSTRATION ----------------
if __name__ == "__main__":
    print("=" * 70)
    print("SMART HOME DEVICE CONTROLLER - DEMONSTRATION")
    print("=" * 70)

    # Create smart devices
    living_room_light = SmartLight("Living Room Light", "Philips Hue")
    thermostat = SmartThermostat("Main Thermostat", "Nest")
    speaker = SmartSpeaker("Kitchen Speaker", "Amazon Echo")

    # Test SmartLight
    print("="*50)
    print("\nTESTING SMART LIGHT")
    print("="*50)
    print(living_room_light)
    living_room_light.power_on()
    living_room_light.set_brightness(75)
    living_room_light.set_color("warm white")
    print(living_room_light)
    living_room_light.power_off()

    # Test SmartThermostat
    print("="*50)
    print("\nTESTING SMART THERMOSTAT")
    print("="*50)
    print(thermostat)
    thermostat.power_on()
    thermostat.set_temperature(68)
    thermostat.set_mode("cool")
    print(thermostat)

    # Test SmartSpeaker
    print("="*50)
    print("\nTESTING SMART SPEAKER")
    print("="*50)
    print(speaker)
    speaker.power_on()
    speaker.set_volume(75)
    speaker.play_song("Imagine by John Lennon")
    print(speaker)

    # Energy cost analysis
    print("="*50)
    print("\nENERGY COST ANALYSIS")
    print("="*50)
    devices = [living_room_light, thermostat, speaker]
    total_daily_cost = 0
    for device in devices:
        cost = device.get_energy_cost()
        total_daily_cost += cost
        print(f"{device.name:30} - Daily Cost: ${cost:6.2f}")
    print(f"{'TOTAL DAILY COST':30} - ${total_daily_cost:.2f}")
    print(f"{'TOTAL MONTHLY COST':30} - ${total_daily_cost * 30:.2f}")
