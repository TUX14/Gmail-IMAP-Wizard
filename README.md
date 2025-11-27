# Gmail IMAP Wizard - Bulk Email Operations 📧⚙️

A powerful Python terminal application to manage Gmail accounts using the IMAP protocol. Perform bulk email operations, view detailed statistics, and export sender lists—all from your command line.

## Features ✨

- **📊 View Inbox Statistics**: Get detailed counts of total, unread, and read emails
- **🔄 Bulk Operations**: Mark all emails as read or unread with a single command
- **👤 Sender-Specific Management**: Filter and manage emails from specific senders
- **📤 Export Sender Lists**: Extract and export all unique sender email addresses to JSON
- **🔒 Secure Authentication**: Support for 2FA with Google App Passwords

## Requirements 📋

- Python 3.6+ 🐍
- Standard Python libraries (no external dependencies required):
  - imaplib
  - getpass
  - email
  - json
  - re
  - time, os, sys
  - webbrowser

## Installation 🛠️

1. Clone this repository:
   git clone https://github.com/TUX14/Gmail-IMAP-Wizard.git
   cd Gmail-IMAP-Wizard

2. Run the program:
   python Gmail-IMAP-Wizard.py

## Setup & Authentication 🔐

### For Accounts WITHOUT Two-Factor Authentication (2FA):
Simply use your regular Gmail password.

### For Accounts WITH Two-Factor Authentication (2FA):
You'll need to generate an App Password:

1. Go to https://myaccount.google.com/apppasswords
2. Sign in to your Google Account
3. Select "Mail" and your device
4. Click "Generate"
5. Copy the 16-character password (without spaces)
6. Use this App Password in the program

Note: The program will automatically open the App Password page if you indicate you have 2FA enabled.

## Usage Guide 📖

### Main Menu Options:

1. View inbox statistics
   - Displays total emails, unread count, and read count

2. Mark ALL emails as READ
   - Marks every unread email in your inbox as read
   - Shows confirmation dialog before executing

3. Mark ALL emails as UNREAD
   - Marks every read email in your inbox as unread
   - Shows confirmation dialog before executing

4. Manage specific sender emails
   - View statistics for a specific sender
   - Mark all emails from a sender as read/unread
   - Perfect for managing newsletters or specific contacts

5. Export sender email addresses
   - Extracts all unique sender email addresses
   - Exports to JSON file (senders.json)
   - Clean format: pure email addresses only
   - Shows progress for large mailboxes

0. Exit program
   - Safely disconnects and closes the application

### Sender Management Submenu:

1. View sender statistics
   - Shows total, unread, and read counts for specific sender

2. Mark sender emails as READ
   - Marks all unread emails from sender as read

3. Mark sender emails as UNREAD
   - Marks all read emails from sender as unread

## Export Format 📄

The sender list export creates a JSON file with clean email addresses:

[
    "contact1@example.com",
    "newsletter@company.com",
    "support@service.com"
]

- Pure email addresses only (no names or formatting)
- Lowercase format for consistency
- Sorted alphabetically
- No duplicates

## Examples 💡

### Example 1: Mark all emails as read
Choose option: 2
→ Confirms 1,234 emails will be affected
→ Type 'y' to confirm
→ Processing animation shows progress
→ Final result displays emails processed

### Example 2: Export sender list
Choose option: 5
→ Collecting senders from 50,883 emails...
→ Progress updates every 1,000 emails
→ Exported to: senders.json
→ Total unique senders: 2,456

### Example 3: Manage specific sender
Choose option: 4
→ Enter sender email: newsletter@company.com
→ View statistics or mark as read/unread
→ Confirmation shows affected email count

## Features in Detail 🔍

### Animated Terminal Interface
- ASCII art logo with smooth animation
- Loading spinners for operations
- Progress indicators for long processes
- Clean, formatted output boxes

### Safety Features
- Confirmation dialogs for bulk operations
- Operations are reversible (read ↔ unread)
- File overwrite protection for exports
- Graceful error handling
- Secure password input (hidden typing)

### Performance Optimizations
- Batch processing (500 emails per batch)
- Progress updates for large mailboxes
- Efficient IMAP queries
- Minimal memory footprint

## Troubleshooting 🔧

### Authentication Failed
- With 2FA: Make sure you're using an App Password, not your regular password
- Without 2FA: Verify your email and password are correct
- Check if "Less secure app access" is enabled (if not using 2FA)

### Connection Timeout
- Check your internet connection
- Verify Gmail IMAP is enabled in your account settings
- Try again in a few minutes (rate limiting)

### Export Showing 0 Senders
- Check if your inbox has emails
- Verify mailbox access permissions
- Some emails may have malformed headers (they're skipped automatically)

### Slow Performance on Large Mailboxes
- This is normal for 50,000+ emails
- Progress indicator shows current status
- First-time exports take longer (subsequent runs use cache)

## Security & Privacy 🔒

- No data storage: Credentials are never saved to disk
- Direct IMAP connection: No third-party servers involved
- Local processing: All operations run on your machine
- Open source: Full code transparency for security audit

## Technical Details ⚙️

### IMAP Protocol
- Uses SSL/TLS encryption (port 993)
- Read-only operations for exports (BODY.PEEK)
- Efficient flag manipulation for read/unread status

### Email Header Decoding
- Supports multiple encodings (UTF-8, ISO-8859-1, etc.)
- Handles malformed headers gracefully
- Extracts pure email addresses using regex

### Batch Processing
- Processes 500 emails per batch for optimal performance
- Reduces memory usage on large mailboxes
- Provides progress feedback every 1,000 emails

## Limitations ⚠️

- Only works with Gmail accounts (IMAP protocol)
- Requires internet connection
- Large mailboxes (100,000+ emails) may take several minutes to export
- Does not support:
  - Multiple mailbox selection
  - Email deletion
  - Folder management
  - Email sending

## Contributing 🤝

Contributions are welcome! Feel free to:
- Report bugs
- Suggest new features
- Submit pull requests
- Improve documentation

## License 📝

This project is open source and available under the MIT License.

## Disclaimer ⚖️

This tool is provided as-is. Always backup important emails before performing bulk operations. The authors are not responsible for any data loss or account issues resulting from the use of this software.

## Support 💬

If you encounter any issues or have questions:
1. Check the Troubleshooting section above
2. Review existing GitHub issues
3. Create a new issue with detailed information

## Changelog 📋

### Version 1.0.1
- Initial release
- Basic inbox statistics
- Bulk read/unread operations
- Sender-specific management
- Sender list export functionality
- Animated terminal UI
- 2FA support with App Passwords

---

Made with ❤️ by TUX14

⭐ Star this repo if you find it useful!
