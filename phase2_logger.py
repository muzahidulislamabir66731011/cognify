
import serial
import csv
from datetime import datetime

SERIAL_PORT = "/dev/ttyACM0"

BAUD_RATE = 115200


def expected_button(stimulus):
    if stimulus == "X":
        return "Button1"

    if stimulus == "Y":
        return "Button2"

    return ""


def human_result(trial, stimulus, status_text, reaction_ms):
    expected = expected_button(stimulus)

    if status_text == "CORRECT":
        return f"Trial {trial}: correct, {stimulus}, {expected}, {reaction_ms} ms"

    elif status_text == "WRONG_BUTTON":
        return f"Trial {trial}: wrong button, {stimulus}, {expected} expected, no reaction time"

    elif status_text == "TWO_BUTTONS":
        return f"Trial {trial}: two buttons, {stimulus}, {expected} expected, no reaction time"

    else:
        return f"Trial {trial}: unknown status {status_text}"


def main():
    print("Starting ESP32 Phase 2 logger...")
    print(f"Serial port: {SERIAL_PORT}")

    try:
        ser = serial.Serial(SERIAL_PORT, BAUD_RATE, timeout=1)
    except serial.SerialException as e:
        print("Could not open serial port.")
        print(e)
        print("")
        print("Check:")
        print("1. ESP32 is connected with a data USB cable.")
        print("2. You selected the correct port, for example /dev/ttyACM0.")
        print("3. No other program is using the port.")
        print("4. Your user has serial permission.")
        print("   You can run: sudo usermod -aG dialout $USER")
        print("   Then log out and log back in.")
        return

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")

    csv_filename = f"phase2_{timestamp}.csv"
    txt_filename = f"phase2_{timestamp}.txt"

    csv_columns = [
        "record_type",
        "esp_millis",
        "phase",
        "trial",
        "stimulus",
        "expected_button",
        "distance_cm",
        "event_name",
        "status_text",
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

            txt_file.write("Phase 2\n\n")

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
                        "",
                        "",
                        distance,
                        "",
                        "",
                        "",
                        "",
                        "",
                        "",
                        ""
                    ])

                    csv_file.flush()

                # Event line:
                # E,esp_millis,phase,trial,stimulus,event_name
                elif record_type == "E" and len(parts) >= 6:
                    esp_millis = parts[1]
                    phase = parts[2]
                    trial = parts[3]
                    stimulus = parts[4]
                    event_name = parts[5]

                    expected = expected_button(stimulus)

                    writer.writerow([
                        "E",
                        esp_millis,
                        phase,
                        trial,
                        stimulus,
                        expected,
                        "",
                        event_name,
                        "",
                        "",
                        "",
                        "",
                        "",
                        ""
                    ])

                    csv_file.flush()

                    if event_name == "PHASE2_START":
                        print("Phase 2 started.")

                    elif event_name == "OLED_ERROR":
                        print("OLED ERROR detected from ESP32.")

                # Result line:
                # R,esp_millis,phase,trial,stimulus,status_text,status_code,reaction_ms
                elif record_type == "R" and len(parts) >= 8:
                    esp_millis = parts[1]
                    phase = parts[2]
                    trial_str = parts[3]
                    stimulus = parts[4]
                    status_text = parts[5]
                    status_code = parts[6]
                    reaction_str = parts[7]

                    expected = expected_button(stimulus)

                    writer.writerow([
                        "R",
                        esp_millis,
                        phase,
                        trial_str,
                        stimulus,
                        expected,
                        "",
                        "",
                        status_text,
                        status_code,
                        reaction_str,
                        "",
                        "",
                        ""
                    ])

                    csv_file.flush()

                    message = human_result(trial_str, stimulus, status_text, reaction_str)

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
                    print("Phase 2 complete.")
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