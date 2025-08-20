# Budget Management App

A modern web application for managing budget indents with full CRUD operations, built using NiceGUI and SQLite.

## Features

✨ **Beautiful Home Page** - Engaging dashboard with statistics and modern design using Tailwind CSS
📝 **Add New Indents** - Easy form to add indent details including name, value, indentor, and status
📊 **View All Indents** - Interactive table view to display all indents with sorting and selection
🔍 **Advanced Search** - Real-time search functionality with multiple filters and instant results
✏️ **Edit Indents** - Click to edit any indent with pre-filled forms
🗑️ **Safe Deletion** - Delete indents with confirmation dialogs to prevent accidental deletion
💾 **SQLite Database** - Persistent storage using `indents.db` SQLite database
🎨 **Responsive UI** - Modern, responsive interface with gradient backgrounds and hover effects

## Screenshots

The application includes:
- **Home Page**: Welcome screen with statistics cards showing total indents, total value, approved count, and pending count
- **Add Indent Page**: Clean form interface for adding new indents
- **View Indents Page**: Table view with advanced search and filter capabilities, selection functionality, and action buttons
- **Search & Filter**: Real-time search by indent name, indentor, status, value, or ID with status filtering
- **Edit Dialog**: Modal popup for editing indent details
- **Delete Confirmation**: Safety dialog before deletion

## Installation

1. Make sure you have Python 3.8+ installed
2. Install dependencies:
   ```bash
   pip install -r requirements.txt
   ```

## Usage

1. Run the application:
   ```bash
   python budget_app.py
   ```

2. Open your browser to `http://localhost:8080`

3. Use the navigation buttons to:
   - **🏠 Home**: View dashboard with statistics
   - **➕ Add Indent**: Add new budget indents
   - **📊 View Indents**: See all indents in table format

## Database Schema

The app uses SQLite with the following table structure:

```sql
CREATE TABLE indents (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    indent_name TEXT NOT NULL,
    indent_value REAL NOT NULL,
    indentor_name TEXT NOT NULL,
    status TEXT NOT NULL DEFAULT 'Pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

## Data Fields

- **Indent Name**: Name/description of the budget indent
- **Indent Value**: Monetary value of the indent
- **Indentor Name**: Name of the person/department making the indent
- **Status**: Current status (Pending, Approved, Rejected, Under Review)

## Tech Stack

- **Backend**: Python with SQLite database
- **Frontend**: NiceGUI framework
- **Styling**: Tailwind CSS classes with custom CSS
- **Components**: Native NiceGUI components (tables, forms, dialogs)

## File Structure

```
app-2/
├── budget_app.py      # Main application file
├── requirements.txt   # Python dependencies
├── README.md         # This file
└── indents.db        # SQLite database (created automatically)
```

## Features Implemented

✅ **Search & Filter Features**
- Real-time search as you type
- Search across multiple fields (name, indentor, status, value, ID)
- Status-based filtering (All, Pending, Approved, Rejected, Under Review)
- Search result statistics and highlighting
- Keyboard shortcuts (Enter to search)
- Clear filters functionality
- Maintains search state during edit/delete operations

✅ **CRUD Operations**
- Create: Add new indents with validation
- Read: View all indents in sortable table
- Update: Edit existing indents with pre-filled forms
- Delete: Remove indents with confirmation dialog

✅ **UI/UX**
- Gradient backgrounds and modern styling
- Responsive design with card layouts
- Interactive table with row selection
- Modal dialogs for edit and delete operations
- Toast notifications for user feedback
- Statistics dashboard with visual cards

✅ **Database**
- SQLite database with automatic table creation
- Proper error handling and transaction management
- Timestamp tracking for created_at and updated_at

✅ **Safety Features**
- Form validation before submission
- Confirmation dialog before deletion
- Error handling with user-friendly messages
- Input sanitization and type checking

## Customization

You can customize the app by:
- Modifying CSS styles in the `ui.add_head_html()` section
- Adding new status options in the select dropdowns
- Extending the database schema for additional fields
- Adding new pages or features to the navigation

## Troubleshooting

If you encounter issues:
1. Ensure all dependencies are installed correctly
2. Check that port 8080 is available
3. Verify Python version is 3.8 or higher
4. Check the console for any error messages

## License

This project is open source and available under the MIT License.
