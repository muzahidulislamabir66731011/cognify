
import serial
import csv
from datetime import datetime

SERIAL_PORT = "/dev/ttyACM0"
BAUD_RATE = 115200


def human_result(trial, status_code, reaction_ms):
    if status_code == 1:
        return f"Trial {trial}: correct, {reaction_ms} ms"

    elif status_code == -1:
        return f"Trial {trial}: wrong button, no reaction time"

    elif status_code == -2:
        return f"Trial {trial}: two buttons, no reaction time"

    else:
        return f"Trial {trial}: unknown status {status_code}"


def main():
    print("Starting ESP32 Phase 1 logger...")
    print(f"Serial port: {SERIAL_PORT}")

    try:
        ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    except serial.SerialException as e:
        print("Could not open serial port.")
        print(e)
        print("")
        print("Check:")
        print("1. ESP32 is connected with a data USB cable.")
        print("2. You selected the correct port, for example /dev/ttyUSB0 or /dev/ttyACM0.")
        print("3. Your user has serial permission.")
        print("   You can run: sudo usermod -aG dialout $USER")
        print("   Then log out and log back in.")
        return

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    csv_filename = f"phase1_{timestamp}.csv"
    txt_filename = f"phase1_{timestamp}.txt"

    csv_columns = [
        "record_type",
        "esp_millis",
        "phase",
        "trial",
        "distance_cm",
        "event_name",
        "status_code",
        "reaction_ms",
        "correct_count",
        "total_trials",
        "accuracy_percent"
    ]

    try:
        with open(csv_filename, "w", newline="") as csv_file, \
             open(txt_filename, "w") as txt_file:

            writer = csv.writer(csv_file)
            writer.writerow(csv_columns)

            txt_file.write("Phase 1\n\n")

            print(f"CSV file: {csv_filename}")
            print(f"Summary file: {txt_filename}")
            print("")
            print("Waiting for ESP32 data...")
            print("Press Ctrl+C to stop.")
            print("")

            while True:
                line = ser.readline().decode("utf-8", errors="ignore").strip()

                if not line:
                    continue

                parts = line.split(",")

                if len(parts) == 0:
                    continue

                record_type = parts[0]

                # Distance line:
                # D,esp_millis,phase,trial,distance_cm
                if record_type == "D" and len(parts) >= 5:
                    esp_millis = parts[1]
                    phase = parts[2]
                    trial = parts[3]
                    distance = parts[4]

                    writer.writerow([
                        "D",
                        esp_millis,
                        phase,
                        trial,
                        distance,
                        "",
                        "",
                        "",
                        "",
                        "",
                        ""
                    ])

                    csv_file.flush()

                # Event line:
                # E,esp_millis,phase,trial,event_name
                elif record_type == "E" and len(parts) >= 5:
                    esp_millis = parts[1]
                    phase = parts[2]
                    trial = parts[3]
                    event_name = parts[4]

                    writer.writerow([
                        "E",
                        esp_millis,
                        phase,
                        trial,
                        "",
                        event_name,
                        "",
                        "",
                        "",
                        "",
                        ""
                    ])

                    csv_file.flush()

                    if event_name == "PHASE1_START":
                        print("Phase 1 started.")

                # Result line:
                # R,esp_millis,phase,trial,status_code,reaction_ms
                elif record_type == "R" and len(parts) >= 6:
                    esp_millis = parts[1]
                    phase = parts[2]
                    trial_str = parts[3]
                    status_str = parts[4]
                    reaction_str = parts[5]

                    writer.writerow([
                        "R",
                        esp_millis,
                        phase,
                        trial_str,
                        "",
                        "",
                        status_str,
                        reaction_str,
                        "",
                        "",
                        ""
                    ])

                    csv_file.flush()

                    try:
                        trial = int(trial_str)
                        status_code = int(status_str)
                        reaction_ms = int(reaction_str)
                    except ValueError:
                        continue

                    message = human_result(trial, status_code, reaction_ms)

                    print(message)

                    txt_file.write(message + "\n")
                    txt_file.flush()

                # Summary line:
                # S,esp_millis,phase,correct_count,total_trials,accuracy_percent
                elif record_type == "S" and len(parts) >= 6:
                    esp_millis = parts[1]
                    phase = parts[2]
                    correct = parts[3]
                    total = parts[4]
                    accuracy = parts[5]

                    writer.writerow([
                        "S",
                        esp_millis,
                        phase,
                        "",
                        "",
                        "",
                        "",
                        "",
                        correct,
                        total,
                        accuracy
                    ])

                    csv_file.flush()

                    summary1 = f"Correct presses: {correct} / {total}"
                    summary2 = f"Accuracy: {accuracy}%"

                    print("")
                    print(summary1)
                    print(summary2)
                    print("")
                    print("Phase complete.")
                    print("You can press Ctrl+C to stop logging.")

                    txt_file.write("\n")
                    txt_file.write(summary1 + "\n")
                    txt_file.write(summary2 + "\n")
                    txt_file.flush()

    except KeyboardInterrupt:
        print("")
        print("Stopped by user.")

    finally:
        ser.close()
        print("Serial port closed.")
        print("Files saved.")


if __name__ == "__main__":
    main()
