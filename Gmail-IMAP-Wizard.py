import imaplib
import getpass
import time
import webbrowser
import os
import sys
import json
import email
from email.header import decode_header
import re
from typing import List, Tuple, Dict

class TerminalUX:
    
    @staticmethod
    def clear_screen():
        os.system('cls' if os.name == 'nt' else 'clear')
    
    @staticmethod
    def print_tux14_art():
        tux14_art = [
            " _______  __   __  __   __  ____   _    __ ",
            "|       ||  | |  ||  |_|  ||    | | |  |  |",
            "|_     _||  | |  ||       | |   | | |__|  |",
            "  |   |  |  |_|  ||       | |   | |       |",
            "  |   |  |       | |     |  |   | |___    |",
            "  |   |  |       ||   _   | |   |     |   |",
            "  |___|  |_______||__| |__| |___|     |___|"
        ]
        
        # Animação da arte ASCII
        for line in tux14_art:
            print(f"   {line}")
            time.sleep(0.1)
        print("\n")
        print("                GMAIL-IMAP-WIZARD")
        print("            Press ENTER to continue...")
        input()
    
    @staticmethod
    def print_header(title: str):
        width = 70
        print('=' * width)
        print(f'{title.upper():^{width}}')
        print('=' * width)
    
    @staticmethod
    def print_box(content_lines: List[str], title: str = ""):
        width = 70
        if title:
            print('-' * width)
            print(f'{title.upper():^{width}}')
            print('-' * width)
        
        for line in content_lines:
            print(f'  {line}')
        
        print('-' * width)
    
    @staticmethod
    def print_success(message: str):
        print(f'[OK] {message}')
    
    @staticmethod
    def print_error(message: str):
        print(f'[ERROR] {message}')
    
    @staticmethod
    def print_warning(message: str):
        print(f'[WARNING] {message}')
    
    @staticmethod
    def print_info(message: str):
        print(f'[INFO] {message}')
    
    @staticmethod
    def animate_loading(message: str, duration: int = 2):
        frames = ['|', '/', '-', '\\']
        end_time = time.time() + duration
        i = 0
        
        while time.time() < end_time:
            print(f'\r{frames[i % len(frames)]} {message}', end='', flush=True)
            i += 1
            time.sleep(0.1)
        print('\r' + ' ' * (len(message) + 10) + '\r', end='', flush=True)


class GmailManager:

    def __init__(self, email_address: str, password: str):
        self.email = email_address
        self.password = password
        self.imap = None
        self.ux = TerminalUX()
    
    @staticmethod
    def decode_email_header(header_value):
        if header_value is None:
            return ""
        
        # Se for um objeto Header, converte para string
        header_str = str(header_value)
        
        try:
            # Tenta decodificar o header
            decoded_parts = decode_header(header_str)
            decoded_string = ""
            
            for part, encoding in decoded_parts:
                if isinstance(part, bytes):
                    if encoding:
                        decoded_string += part.decode(encoding, errors='ignore')
                    else:
                        decoded_string += part.decode('utf-8', errors='ignore')
                else:
                    decoded_string += str(part)
            
            return decoded_string
        except Exception:
            return header_str
    
    @staticmethod
    def extract_email_address(raw_email: str) -> str:
        if not raw_email:
            return ""
        
        # Converte para string se necessário
        raw_email = str(raw_email)
        
        # Procura por email entre < >
        match = re.search(r'<([^>]+)>', raw_email)
        if match:
            return match.group(1).strip().lower()
        
        # Se não tem < >, tenta extrair email diretamente
        match = re.search(r'[\w\.-]+@[\w\.-]+\.\w+', raw_email)
        if match:
            return match.group(0).strip().lower()
        
        return ""
    
    def connect(self) -> bool:
        try:
            self.ux.animate_loading("CONNECTING TO GMAIL SERVER")
            self.imap = imaplib.IMAP4_SSL('imap.gmail.com', 993)
            self.imap.login(self.email, self.password)
            self.ux.print_success("CONNECTION ESTABLISHED SUCCESSFULLY")
            return True
        except imaplib.IMAP4.error as e:
            self.ux.print_error(f"AUTHENTICATION ERROR: {e}")
            self.ux.print_info("IF YOU HAVE 2FA, USE AN APP PASSWORD")
            self.ux.print_info("GENERATE AT: https://myaccount.google.com/apppasswords")
            return False
        except Exception as e:
            self.ux.print_error(f"CONNECTION ERROR: {e}")
            return False
    
    def disconnect(self):
        if self.imap:
            try:
                self.imap.close()
                self.imap.logout()
                self.ux.print_success("CONNECTION CLOSED")
            except:
                pass

    def get_mailbox_stats(self, mailbox: str = 'INBOX') -> Dict[str, int]:
        try:
            self.imap.select(mailbox)
            
            status, messages = self.imap.search(None, 'ALL')
            total = len(messages[0].split()) if status == 'OK' else 0
            
            status, messages = self.imap.search(None, 'UNSEEN')
            unread = len(messages[0].split()) if status == 'OK' else 0
            
            read = total - unread
            
            return {
                'total': total,
                'unread': unread,
                'read': read,
                'mailbox': mailbox
            }
        except Exception as e:
            self.ux.print_error(f"ERROR GETTING STATISTICS: {e}")
            return {'total': 0, 'unread': 0, 'read': 0, 'mailbox': mailbox}

    def get_sender_stats(self, sender_email: str, mailbox: str = 'INBOX') -> Dict[str, int]:
        try:
            self.imap.select(mailbox)
            
            status, messages = self.imap.search(None, f'FROM "{sender_email}"')
            total = len(messages[0].split()) if status == 'OK' else 0
            
            status, messages = self.imap.search(None, f'UNSEEN FROM "{sender_email}"')
            unread = len(messages[0].split()) if status == 'OK' else 0
            
            read = total - unread
            
            return {
                'total': total,
                'unread': unread,
                'read': read,
                'sender': sender_email
            }
        except Exception as e:
            self.ux.print_error(f"ERROR GETTING SENDER STATISTICS: {e}")
            return {'total': 0, 'unread': 0, 'read': 0, 'sender': sender_email}

    def display_stats(self, stats: Dict, entity_type: str = "mailbox"):
        if entity_type == "mailbox":
            content = [
                f"TOTAL EMAILS: {stats['total']}",
                f"UNREAD: {stats['unread']}",
                f"READ: {stats['read']}"
            ]
            self.ux.print_box(content, "INBOX STATISTICS")
        else:
            content = [
                f"SENDER: {stats['sender']}",
                f"TOTAL EMAILS: {stats['total']}",
                f"UNREAD: {stats['unread']}",
                f"READ: {stats['read']}"
            ]
            self.ux.print_box(content, "SENDER STATISTICS")

    def mark_all_as_read(self, mailbox: str = 'INBOX') -> Tuple[bool, int]:
        try:
            self.ux.animate_loading(f"ACCESSING {mailbox}")
            self.imap.select(mailbox)
            
            status, messages = self.imap.search(None, 'UNSEEN')
            if status != 'OK':
                self.ux.print_error("ERROR SEARCHING EMAILS")
                return False, 0
            
            email_ids = messages[0].split()
            total = len(email_ids)
            
            if total == 0:
                self.ux.print_success("NO UNREAD EMAILS")
                return True, 0
            
            self.ux.print_info(f"FOUND {total} UNREAD EMAILS")
            
            if email_ids:
                email_ids_str = b','.join(email_ids).decode()
                self.ux.animate_loading("MARKING EMAILS AS READ", 1)
                self.imap.store(email_ids_str, '+FLAGS', '\\Seen')
            
            self.ux.print_success(f"COMPLETED! {total} EMAILS MARKED AS READ")
            return True, total
            
        except Exception as e:
            self.ux.print_error(f"ERROR MARKING EMAILS AS READ: {e}")
            return False, 0

    def mark_all_as_unread(self, mailbox: str = 'INBOX') -> Tuple[bool, int]:
        try:
            self.ux.animate_loading(f"ACCESSING {mailbox}")
            self.imap.select(mailbox)
            
            status, messages = self.imap.search(None, 'SEEN')
            if status != 'OK':
                self.ux.print_error("ERROR SEARCHING EMAILS")
                return False, 0
            
            email_ids = messages[0].split()
            total = len(email_ids)
            
            if total == 0:
                self.ux.print_success("NO READ EMAILS")
                return True, 0
            
            self.ux.print_info(f"FOUND {total} READ EMAILS")
            
            if email_ids:
                email_ids_str = b','.join(email_ids).decode()
                self.ux.animate_loading("MARKING EMAILS AS UNREAD", 1)
                self.imap.store(email_ids_str, '-FLAGS', '\\Seen')
            
            self.ux.print_success(f"COMPLETED! {total} EMAILS MARKED AS UNREAD")
            return True, total
            
        except Exception as e:
            self.ux.print_error(f"ERROR MARKING EMAILS AS UNREAD: {e}")
            return False, 0

    def mark_sender_as_read(self, sender_email: str, mailbox: str = 'INBOX') -> Tuple[bool, int]:
        try:
            self.ux.animate_loading(f"ACCESSING {mailbox}")
            self.imap.select(mailbox)
            
            status, messages = self.imap.search(None, f'UNSEEN FROM "{sender_email}"')
            if status != 'OK':
                self.ux.print_error("ERROR SEARCHING EMAILS")
                return False, 0
            
            email_ids = messages[0].split()
            total = len(email_ids)
            
            if total == 0:
                self.ux.print_success(f"NO UNREAD EMAILS FROM {sender_email}")
                return True, 0
            
            self.ux.print_info(f"FOUND {total} UNREAD EMAILS FROM {sender_email}")
            
            if email_ids:
                email_ids_str = b','.join(email_ids).decode()
                self.ux.animate_loading(f"MARKING {sender_email} EMAILS AS READ", 1)
                self.imap.store(email_ids_str, '+FLAGS', '\\Seen')
            
            self.ux.print_success(f"COMPLETED! {total} EMAILS FROM {sender_email} MARKED AS READ")
            return True, total
            
        except Exception as e:
            self.ux.print_error(f"ERROR MARKING EMAILS AS READ: {e}")
            return False, 0

    def mark_sender_as_unread(self, sender_email: str, mailbox: str = 'INBOX') -> Tuple[bool, int]:
        try:
            self.ux.animate_loading(f"ACCESSING {mailbox}")
            self.imap.select(mailbox)
            
            status, messages = self.imap.search(None, f'SEEN FROM "{sender_email}"')
            if status != 'OK':
                self.ux.print_error("ERROR SEARCHING EMAILS")
                return False, 0
            
            email_ids = messages[0].split()
            total = len(email_ids)
            
            if total == 0:
                self.ux.print_success(f"NO READ EMAILS FROM {sender_email}")
                return True, 0
            
            self.ux.print_info(f"FOUND {total} READ EMAILS FROM {sender_email}")
            
            if email_ids:
                email_ids_str = b','.join(email_ids).decode()
                self.ux.animate_loading(f"MARKING {sender_email} EMAILS AS UNREAD", 1)
                self.imap.store(email_ids_str, '-FLAGS', '\\Seen')
            
            self.ux.print_success(f"COMPLETED! {total} EMAILS FROM {sender_email} MARKED AS UNREAD")
            return True, total
            
        except Exception as e:
            self.ux.print_error(f"ERROR MARKING EMAILS AS UNREAD: {e}")
            return False, 0


    def export_all_senders(self, mailbox='INBOX', json_path='senders.json'):
        try:
            self.imap.select(mailbox)
            status, msg_ids_data = self.imap.search(None, "ALL")
            if status != "OK":
                self.ux.print_error("ERROR FETCHING EMAIL LIST")
                return False
            
            msg_ids = msg_ids_data[0].split()
            total = len(msg_ids)

            if total == 0:
                self.ux.print_warning("NO EMAILS FOUND IN MAILBOX")
                return False

            senders = set()
            processed = 0

            self.ux.print_info(f"COLLECTING SENDERS FROM {total} EMAILS...")

            batch = 500
            for i in range(0, total, batch):
                batch_ids = msg_ids[i:i+batch]
                batch_str = b','.join(batch_ids)

                status, data = self.imap.fetch(batch_str, '(BODY.PEEK[HEADER.FIELDS (FROM)])')
                if status != "OK":
                    continue

                for response in data:
                    if isinstance(response, tuple):
                        try:
                            msg = email.message_from_bytes(response[1])
                            sender = msg.get("From")
                            
                            if sender:
                                # Decodifica o header
                                decoded_sender = self.decode_email_header(sender)
                                # Extrai apenas o email
                                clean_email = self.extract_email_address(decoded_sender)
                                
                                if clean_email and '@' in clean_email:
                                    senders.add(clean_email)
                            
                            processed += 1
                            
                            # Mostra progresso a cada 1000 emails
                            if processed % 1000 == 0:
                                print(f'\rProcessed: {processed}/{total} emails...', end='', flush=True)
                        
                        except Exception as e:
                            # Ignora emails com problemas de encoding
                            continue

            print(f'\rProcessed: {processed}/{total} emails... Done!     ')

            if os.path.exists(json_path):
                overwrite = input(f"\n{json_path} already exists. Overwrite? (y/N): ").strip().lower()
                if overwrite != 'y':
                    self.ux.print_warning("EXPORT CANCELLED")
                    return False

            with open(json_path, 'w', encoding='utf-8') as f:
                json.dump(sorted(list(senders)), f, indent=4, ensure_ascii=False)

            self.ux.print_success(f"SENDERS EXPORTED TO: {json_path}")
            self.ux.print_info(f"TOTAL UNIQUE SENDERS: {len(senders)}")
            return True

        except Exception as e:
            self.ux.print_error(f"ERROR EXPORTING SENDERS: {e}")
            return False


def show_confirmation_dialog(operation: str, count: int, extra_info: str = ""):
    print('\n' + '=' * 70)
    print('OPERATION CONFIRMATION')
    print('=' * 70)
    print(f'OPERATION: {operation}')
    print(f'QUANTITY: {count} emails will be affected')
    if extra_info:
        print(f'DETAILS: {extra_info}')
    print()
    print('This operation can be reversed')
    print('=' * 70)

def show_main_menu():
    TerminalUX.clear_screen()
    TerminalUX.print_header("GMAIL MANAGER - BULK EMAIL OPERATIONS")
    
    print("\nMAIN OPTIONS:")
    print("1. View inbox statistics")
    print("2. Mark ALL emails as READ")
    print("3. Mark ALL emails as UNREAD")
    print("4. Manage specific sender emails")
    print("5. Export sender email addresses")
    print("0. Exit program")
    print("-" * 50)

def show_sender_menu():
    print("\nMANAGE SPECIFIC SENDER:")
    print("1. View sender statistics")
    print("2. Mark sender emails as READ")
    print("3. Mark sender emails as UNREAD")
    print("0. Return to main menu")
    print("-" * 50)


def get_email_input():
    while True:
        email_addr = input('\nEnter your email: ').strip()
        if '@' in email_addr and '.' in email_addr:
            return email_addr
        else:
            TerminalUX.print_warning("Please enter a valid email!")

def get_sender_input():
    while True:
        sender = input('\nEnter sender email: ').strip()
        if '@' in sender and '.' in sender:
            return sender
        else:
            TerminalUX.print_warning("Please enter a valid email!")


def setup_authentication():
    TerminalUX.clear_screen()
    TerminalUX.print_header("GMAIL ACCESS CONFIGURATION")
    
    print("\nLet's configure your access:")
    email_addr = get_email_input()
    
    print('\nPASSWORD SETUP:')
    print("- If NO 2FA: use your normal password")
    print("- If HAS 2FA: use an App Password")
    print("-" * 50)
    
    need_app_password = input('\nDo you have two-factor authentication enabled? (y/N): ').strip().lower()
    
    if need_app_password == 'y':
        print('\nYou will need to use an App Password!')
        print('\nOpening Google App Passwords site...')
        webbrowser.open('https://myaccount.google.com/apppasswords')
        print('Tip: App password is a 16-character sequence without spaces')
        input('\nPress Enter after generating the app password...')
    
    print('\nNOW ENTER THE PASSWORD:')
    password = getpass.getpass('   Password: ')
    
    return email_addr, password


def main():
    try:
        TerminalUX.clear_screen()
        TerminalUX.print_tux14_art()
        
        email_addr, password = setup_authentication()
        
        gmail = GmailManager(email_addr, password)
        
        if not gmail.connect():
            TerminalUX.print_error("Connection failed! Check your credentials.")
            input('\nPress Enter to exit...')
            return
        
        while True:
            show_main_menu()
            choice = input('\nChoose an option (0-5): ').strip()
            
            if choice == '0':
                TerminalUX.print_success("Exiting Gmail Manager...")
                break
                
            elif choice == '1':
                stats = gmail.get_mailbox_stats()
                gmail.display_stats(stats, "mailbox")
                input('\nPress Enter to continue...')
                
            elif choice == '2':
                stats = gmail.get_mailbox_stats()
                
                if stats['unread'] == 0:
                    TerminalUX.print_success("No unread emails!")
                    input('\nPress Enter to continue...')
                    continue
                
                show_confirmation_dialog(
                    "MARK ALL EMAILS AS READ", 
                    stats['unread'],
                    "All unread emails will be marked as read"
                )
                
                confirm = input('\nConfirm operation? (y/N): ').strip().lower()
                if confirm == 'y':
                    success, processed = gmail.mark_all_as_read()
                    if success:
                        time.sleep(1)
                        new_stats = gmail.get_mailbox_stats()
                        print(f'\nFINAL RESULT:')
                        print(f'   Emails processed: {processed}')
                        print(f'   Remaining unread: {new_stats["unread"]}')
                else:
                    TerminalUX.print_warning("Operation cancelled")
                input('\nPress Enter to continue...')
                    
            elif choice == '3':
                stats = gmail.get_mailbox_stats()
                read_count = stats['read']
                
                if read_count == 0:
                    TerminalUX.print_success("No read emails!")
                    input('\nPress Enter to continue...')
                    continue
                
                show_confirmation_dialog(
                    "MARK ALL EMAILS AS UNREAD", 
                    read_count,
                    "All read emails will be marked as unread"
                )
                
                confirm = input('\nConfirm operation? (y/N): ').strip().lower()
                if confirm == 'y':
                    success, processed = gmail.mark_all_as_unread()
                    if success:
                        time.sleep(1)
                        new_stats = gmail.get_mailbox_stats()
                        print(f'\nFINAL RESULT:')
                        print(f'   Emails processed: {processed}')
                        print(f'   Total unread: {new_stats["unread"]}')
                else:
                    TerminalUX.print_warning("Operation cancelled")
                input('\nPress Enter to continue...')
                    
            elif choice == '4':
                while True:
                    TerminalUX.clear_screen()
                    TerminalUX.print_header("SENDER MANAGEMENT")
                    show_sender_menu()
                    
                    sub_choice = input('\nChoose an option (0-3): ').strip()
                    
                    if sub_choice == '0':
                        break
                    elif sub_choice in ['1', '2', '3']:
                        sender = get_sender_input()
                        stats = gmail.get_sender_stats(sender)
                        
                        if sub_choice == '1':
                            gmail.display_stats(stats, "sender")
                            input('\nPress Enter to continue...')
                            
                        elif sub_choice == '2':
                            if stats['unread'] == 0:
                                TerminalUX.print_success(f"No unread emails from {sender}!")
                                input('\nPress Enter to continue...')
                                continue
                            
                            show_confirmation_dialog(
                                f"MARK {sender} EMAILS AS READ", 
                                stats['unread'],
                                f"All unread emails from {sender} will be marked as read"
                            )
                            
                            confirm = input('\nConfirm operation? (y/N): ').strip().lower()
                            if confirm == 'y':
                                success, processed = gmail.mark_sender_as_read(sender)
                                if success:
                                    time.sleep(1)
                                    new_stats = gmail.get_sender_stats(sender)
                                    print(f'\nFINAL RESULT:')
                                    print(f'   Emails processed: {processed}')
                                    print(f'   Sender: {sender}')
                                    print(f'   Remaining unread: {new_stats["unread"]}')
                            else:
                                TerminalUX.print_warning("Operation cancelled")
                            input('\nPress Enter to continue...')
                            
                        elif sub_choice == '3':
                            if stats['read'] == 0:
                                TerminalUX.print_success(f"No read emails from {sender}!")
                                input('\nPress Enter to continue...')
                                continue
                            
                            show_confirmation_dialog(
                                f"MARK {sender} EMAILS AS UNREAD", 
                                stats['read'],
                                f"All read emails from {sender} will be marked as unread"
                            )
                            
                            confirm = input('\nConfirm operation? (y/N): ').strip().lower()
                            if confirm == 'y':
                                success, processed = gmail.mark_sender_as_unread(sender)
                                if success:
                                    time.sleep(1)
                                    new_stats = gmail.get_sender_stats(sender)
                                    print(f'\nFINAL RESULT:')
                                    print(f'   Emails processed: {processed}')
                                    print(f'   Sender: {sender}')
                                    print(f'   Total unread: {new_stats["unread"]}')
                            else:
                                TerminalUX.print_warning("Operation cancelled")
                            input('\nPress Enter to continue...')
                    else:
                        TerminalUX.print_error("Invalid option!")
                        input('\nPress Enter to continue...')

            elif choice == '5':
                TerminalUX.print_info("Exporting sender email addresses...")
                gmail.export_all_senders()
                input("\nPress Enter to continue...")

            else:
                TerminalUX.print_error("Invalid option!")
                input('\nPress Enter to continue...')
                
    except KeyboardInterrupt:
        TerminalUX.print_warning("\nOperation interrupted by user!")
    finally:
        if 'gmail' in locals():
            gmail.disconnect()


if __name__ == '__main__':
    main()
