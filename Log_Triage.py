import re
import logging
import os
import threading
import customtkinter as cs
from concurrent.futures import ThreadPoolExecutor
import json
import csv
import docx


logging.basicConfig(filename='app.log', level=logging.DEBUG,
                    format = '%(asctime)s:%(levelname)s: Line %(lineno)d :%(message)s')


def read_from_json(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as fj:
            data = json.load(fj)
            return json.dumps(data, ensure_ascii=False)

    except Exception as e:
        logging.error(f"Error reading file {e}")
        return ""


def read_from_csv(filepath):
    try:
        content_lines = []
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as csv_file:
            for line in csv_file:
                content_lines.append(line)

            return "".join(content_lines)

    except Exception as e:
        logging.error(f"Error reading file {e}")
        return ""


def read_from_text(filepath):
    try:
        with open(filepath, 'r', encoding='utf-8', errors='ignore') as fr:
            return fr.read()
    except Exception as e:
        logging.error(f"Error reading file {e}")
        return ""


def read_from_docx(filepath):

    try:
        doc = docx.Document(filepath)
        full_text = []
        for paragraph in doc.paragraphs :
            if paragraph.text.strip():
                full_text.append(paragraph.text)

        return "\n".join(full_text)
    except Exception as e:
        logging.error(f"Error reading docx {e}")
        return ""


def save_to_json(data, output_path):
    try:
        with open(output_path, 'w', encoding='utf-8', errors='ignore') as wj:
            json.dump(data, wj, ensure_ascii=False, indent=4)
            return True

    except Exception as e:
        logging.error(f"Error saving file {e}")
        return False


def save_to_csv(data, output_path):
    try:
        with open(output_path, 'w', encoding='utf-8-sig', errors='ignore', newline='') as wc:
            if isinstance(data, list) and len(data) > 0 :

                if isinstance(data[0], dict) :
                    fieldnames = data[0].keys()
                    writer = csv.DictWriter(wc, fieldnames=fieldnames)
                    writer.writeheader()
                    writer.writerows(data)
                else :
                    writer = csv.writer(wc)
                    for item in data:
                        writer.writerow([item] if not isinstance(item, (list, tuple)) else item)

            elif isinstance(data, dict):
                writer = csv.writer(wc)
                writer.writerow(["key", "value"])

                for key, value in data.items():
                    writer.writerow([key, value])
            else:
                writer = csv.writer(wc)
                writer.writerow([str(data)])
        return True

    except Exception as e:
        logging.error(f"Error saving file {e}")
        return False


def save_to_text(data, output_path):
    try:
        with open(output_path, 'w', encoding='utf-8', errors='ignore') as fw:
            fw.write(str(data))
        return True

    except Exception as e:
        logging.error(f"Error saving file {e}")
        return False


def save_to_docx(data, output_path):
    try:
        doc = docx.Document()
        doc.add_heading('Extracted Data Report', level=1)

        if isinstance(data, (list,tuple)):
            for item in data:
                doc.add_paragraph(str(item), style='List Bullet')

        elif isinstance(data, dict):
            for key, value in data.items():
                doc.add_paragraph(f"{key}: {value}")

        else:
            doc.add_paragraph(str(data))

        doc.save(output_path)
    except Exception as e:
        logging.error(f"Error saving docx: {e}")


def Regex_list(content, selected_patterns):
    results = {}

    patterns_map = {
        'numbers' : re.compile(r'(?<!\d)(?:\+\d{sending request to gemini,3}[-.\s]?)?\(?\d{2,4}\)?[-.\s]?\d{3,4}[-.\s]?\d{3,4}(?!\d)'),

        'emails' : re.compile(r'[a-zA-Z0-9.-]+@[a-zA-Z-]+\.\w+'),

        'IP' : re.compile(r'\b\d{sending request to gemini,3}\.\d{sending request to gemini,3}\.\d{sending request to gemini,3}\.\d{sending request to gemini,3}\b'),

        'Errors' : re.compile('(?i)\b(error|fatal|critical|exception|failed|warning)\b')

    }

    for key in selected_patterns:
        if key in patterns_map:
            unique_matches = set()
            for match in patterns_map[key].finditer(content):
                unique_matches.add(match.group())

            results[key] = sorted(unique_matches)

    return results


def file_dispatcher(filepath):
    if filepath.endswith(('.txt','.log')):
        return read_from_text(filepath)

    elif filepath.endswith('.csv'):
        return read_from_csv(filepath)

    elif filepath.endswith('.json'):
        return read_from_json(filepath)

    elif filepath.endswith('.docx'):
        return read_from_docx(filepath)

    return ""


def extract_log_data(target_path, selected_patterns, output_format = 'txt', output_path='results'):

    logging.info('the programme started ')
    file_to_process = []
    try:
        if os.path.isdir(target_path):

            logging.info(f'start reading the directory...{target_path}')

            for root, dirs, files in os.walk(target_path):
                for file in files:
                    full_path = os.path.join(root, file)
                    file_to_process.append(full_path)

        elif os.path.isfile(target_path):

            logging.info(f'start reading the file...{target_path}')

            file_to_process.append(target_path)

        else:
            return False, "Invalid path! please enter a valid file or directory "

        all_extracted_results = {}

        def process_single_file(file_path):
            content = file_dispatcher(file_path)
            if content:
                return Regex_list(content, selected_patterns)
            return {}

        with ThreadPoolExecutor(max_workers=4) as executor:
            futures = [executor.submit(process_single_file, fp) for fp in file_to_process]

            for future in futures:
                extracted = future.result()
                for pattern_key, matches in extracted.items():
                    if pattern_key not in all_extracted_results:
                        all_extracted_results[pattern_key] = set()
                    for match in matches:
                        all_extracted_results[pattern_key].add(match)

        final_data_to_save = {}
        for key, values in all_extracted_results.items():
            final_data_to_save[key] = sorted(list(values))

        final_output_filename = f"{output_path}.{output_format}"

        if output_format == 'json':
            save_to_json(final_data_to_save, final_output_filename)
        elif output_format == 'csv':
            save_to_csv(final_data_to_save, final_output_filename)
        elif output_format == 'docx':
            save_to_docx(final_data_to_save, final_output_filename)
        else:
            text_content = ""
            for k, vals in final_data_to_save.items():
                text_content += f"* {k.upper()} :\n"
                for v in vals:
                    text_content += f"  - {v}\n"
                text_content += "\n"
            save_to_text(text_content, final_output_filename)

        logging.info('the programme end successfully')
        return True, f"Successfully processed {len(file_to_process)} file(s) and saved as .{output_format}!"


    except FileNotFoundError:
        logging.error("this file you entered not found")
        return False,"file not found"
    except PermissionError:
        logging.error("you don't have Permission to this file")
        return False,"you don't have permission"
    except UnicodeDecodeError:
        logging.error("error in decode the file")
        return False,"error in decode the file"


def main():

    cs.set_appearance_mode("system")
    cs.set_default_color_theme("dark-blue")

    root = cs.CTk()
    root.geometry("700x600")

    frame = cs.CTkFrame(master=root)
    frame.pack(pady=40, padx=60, fill="both", expand=True)

    label = cs.CTkLabel(master=frame, text="Log Triage for Ops and IT", font=("Roboto", 24, "bold"))
    label.pack(pady=20, padx=18)

    entry1 = cs.CTkEntry(master=frame, placeholder_text="Enter file\directory path here", width=400)
    entry1.pack(pady=15, padx=18)


    def browse_file():

        file_selected = cs.filedialog.askopenfilename()
        if file_selected:
            entry1.delete(0, 'end')
            entry1.insert(0, file_selected)


    browse_btn = cs.CTkButton(master=frame, text='Browse File', command=browse_file, border_width=1)
    browse_btn.pack(pady=5)

    format_label = cs.CTkLabel(master=frame, text="Select Output Format:", font=("Roboto", 12))
    format_label.pack(pady=(5, 0))

    format_menu = cs.CTkOptionMenu(master=frame, values=["txt", "json", "csv", "docx"])
    format_menu.pack(pady=5, padx=18)
    format_menu.set("txt")

    status_label = cs.CTkLabel(master=frame, text="", font=("Roboto", 14))

    patterns_label = cs.CTkLabel(master=frame, text="Select Patterns to Extract:", font=("Roboto", 12, "bold"))
    patterns_label.pack(pady=(10, 0))

    num_var = cs.IntVar(value=1)
    email_var = cs.IntVar(value=1)
    ip_var = cs.IntVar(value=1)
    error_var = cs.IntVar(value=1)

    chk_numbers = cs.CTkCheckBox(master=frame, text="Phone Numbers", variable=num_var)
    chk_numbers.pack(anchor="w", padx=100, pady=2)

    chk_emails = cs.CTkCheckBox(master=frame, text="Emails", variable=email_var)
    chk_emails.pack(anchor="w", padx=100, pady=2)

    chk_ip = cs.CTkCheckBox(master=frame, text="IP Addresses", variable=ip_var)
    chk_ip.pack(anchor="w", padx=100, pady=2)

    chk_errors = cs.CTkCheckBox(master=frame, text="Errors / Warnings", variable=error_var)
    chk_errors.pack(anchor="w", padx=100, pady=2)

    def start_extraction():
        filepath = entry1.get().strip().strip('"')
        selected_format = format_menu.get()

        selected_patterns = []
        if num_var.get() == 1:
            selected_patterns.append('numbers')
        if email_var.get() == 1:
            selected_patterns.append('emails')
        if ip_var.get() == 1:
            selected_patterns.append('IP')
        if error_var.get() == 1:
            selected_patterns.append('Errors')

        if not filepath:
            status_label.configure(text="Please enter a file path first!", text_color="orange")
            return

        if not selected_patterns:
            status_label.configure(text="Please select at least one pattern!", text_color="orange")
            return

        if os.path.exists(filepath):
            status_label.configure(text="Processing...", text_color="blue")

            def run_in_background():
                success, message = extract_log_data(filepath, selected_patterns, output_format=selected_format)
                if success:
                    status_label.configure(text=message, text_color="green")
                else:
                    status_label.configure(text=message, text_color="red")

            threading.Thread(target=run_in_background, daemon=True).start()
        else:
            status_label.configure(text="File does not exist, check the path!", text_color="red")

    button = cs.CTkButton(master=frame, text="Extract", command=start_extraction)
    button.pack(pady=15, padx=18)
    status_label.pack(pady=15, padx=18)

    root.mainloop()

if __name__ == '__main__':
    main()
