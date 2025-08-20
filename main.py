#!/usr/bin/env python3
"""
Budget Management App - Indent Management System
A modern web application for managing budget indents with CRUD operations.
"""

import sqlite3
import os
from datetime import datetime
from typing import List, Dict, Any, Optional
from dataclasses import dataclass

from nicegui import ui, app
from nicegui.events import ValueChangeEventArguments


@dataclass
class Indent:
    """Data class for Indent records"""
    id: Optional[int] = None
    indent_name: str = ""
    indent_value: float = 0.0
    indentor_name: str = ""
    status: str = "Pending"
    created_at: Optional[str] = None
    updated_at: Optional[str] = None


class DatabaseManager:
    """Database manager for SQLite operations"""
    
    def __init__(self, db_path: str = "indents.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database and create tables"""
        with sqlite3.connect(self.db_path) as conn:
            cursor = conn.cursor()
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS indents (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    indent_name TEXT NOT NULL,
                    indent_value REAL NOT NULL,
                    indentor_name TEXT NOT NULL,
                    status TEXT NOT NULL DEFAULT 'Pending',
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                )
            ''')
            conn.commit()
    
    def add_indent(self, indent: Indent) -> bool:
        """Add a new indent to the database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    INSERT INTO indents (indent_name, indent_value, indentor_name, status)
                    VALUES (?, ?, ?, ?)
                ''', (indent.indent_name, indent.indent_value, indent.indentor_name, indent.status))
                conn.commit()
                return True
        except Exception as e:
            print(f"Error adding indent: {e}")
            return False
    
    def get_all_indents(self) -> List[Dict[str, Any]]:
        """Get all indents from the database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    SELECT id, indent_name, indent_value, indentor_name, status, 
                           created_at, updated_at FROM indents ORDER BY created_at DESC
                ''')
                rows = cursor.fetchall()
                return [
                    {
                        'id': row[0],
                        'indent_name': row[1],
                        'indent_value': row[2],
                        'indentor_name': row[3],
                        'status': row[4],
                        'created_at': row[5],
                        'updated_at': row[6]
                    }
                    for row in rows
                ]
        except Exception as e:
            print(f"Error fetching indents: {e}")
            return []
    
    def update_indent(self, indent_id: int, indent: Indent) -> bool:
        """Update an existing indent"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('''
                    UPDATE indents 
                    SET indent_name = ?, indent_value = ?, indentor_name = ?, 
                        status = ?, updated_at = CURRENT_TIMESTAMP
                    WHERE id = ?
                ''', (indent.indent_name, indent.indent_value, indent.indentor_name, 
                      indent.status, indent_id))
                conn.commit()
                return cursor.rowcount > 0
        except Exception as e:
            print(f"Error updating indent: {e}")
            return False
    
    def delete_indent(self, indent_id: int) -> bool:
        """Delete an indent from the database"""
        try:
            with sqlite3.connect(self.db_path) as conn:
                cursor = conn.cursor()
                cursor.execute('DELETE FROM indents WHERE id = ?', (indent_id,))
                conn.commit()
                return cursor.rowcount > 0
        except Exception as e:
            print(f"Error deleting indent: {e}")
            return False


class BudgetManagementApp:
    """Main application class"""
    
    def __init__(self):
        self.db = DatabaseManager()
        self.selected_indent = None
        self.grid_element = None
        self.edit_dialog = None
        self.delete_dialog = None
        
        # Form inputs
        self.indent_name_input = None
        self.indent_value_input = None
        self.indentor_name_input = None
        self.status_select = None
        
        # Edit form inputs
        self.edit_indent_name_input = None
        self.edit_indent_value_input = None
        self.edit_indentor_name_input = None
        self.edit_status_select = None
        
        self.setup_ui()
    
    def setup_ui(self):
        """Setup the main UI"""
        # Custom CSS for better styling
        ui.add_head_html('''
            <style>
                .gradient-bg {
                    background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
                }
                .card-shadow {
                    box-shadow: 0 10px 25px rgba(0,0,0,0.1);
                }
                .btn-primary {
                    background: linear-gradient(45deg, #667eea, #764ba2);
                    border: none;
                    color: white;
                    padding: 12px 24px;
                    border-radius: 8px;
                    font-weight: 600;
                    transition: all 0.3s ease;
                }
                .btn-primary:hover {
                    transform: translateY(-2px);
                    box-shadow: 0 5px 15px rgba(0,0,0,0.2);
                }
                .stats-card {
                    background: white;
                    border-radius: 15px;
                    padding: 20px;
                    text-align: center;
                    box-shadow: 0 5px 15px rgba(0,0,0,0.08);
                    transition: transform 0.3s ease;
                }
                .stats-card:hover {
                    transform: translateY(-5px);
                }
            </style>
        ''')
        
        with ui.header().classes('gradient-bg text-white shadow-lg'):
            with ui.row().classes('w-full items-center justify-between px-6'):
                ui.label('💰 Budget Management System').classes('text-2xl font-bold')
                ui.button('🏠 Home', on_click=self.show_home_page).classes('btn-primary')
        
        # Main container
        self.content_container = ui.column().classes('w-full min-h-screen bg-gray-50')
        
        # Show home page by default
        self.show_home_page()
    
    def show_home_page(self):
        """Display the home page"""
        self.content_container.clear()
        
        with self.content_container:
            # Hero Section
            with ui.column().classes('w-full gradient-bg text-white py-16 px-8 text-center'):
                ui.label('Welcome to Budget Management System').classes('text-4xl font-bold mb-4')
                ui.label('Efficiently manage your budget indents with our modern interface').classes('text-xl opacity-90 mb-8')
                
                with ui.row().classes('gap-4 justify-center'):
                    ui.button('📝 Add New Indent', on_click=self.show_add_indent_page).classes('btn-primary text-lg px-8 py-4')
                    ui.button('📊 View All Indents', on_click=self.show_indents_page).classes('btn-primary text-lg px-8 py-4')
            
            # Stats Section
            with ui.row().classes('w-full max-w-6xl mx-auto px-8 py-16 gap-8'):
                stats = self.get_stats()
                
                with ui.card().classes('stats-card flex-1'):
                    ui.label('📊').classes('text-4xl mb-2')
                    ui.label(str(stats['total_indents'])).classes('text-3xl font-bold text-blue-600')
                    ui.label('Total Indents').classes('text-gray-600')
                
                with ui.card().classes('stats-card flex-1'):
                    ui.label('💰').classes('text-4xl mb-2')
                    ui.label(f"${stats['total_value']:,.2f}").classes('text-3xl font-bold text-green-600')
                    ui.label('Total Value').classes('text-gray-600')
                
                with ui.card().classes('stats-card flex-1'):
                    ui.label('✅').classes('text-4xl mb-2')
                    ui.label(str(stats['approved_count'])).classes('text-3xl font-bold text-purple-600')
                    ui.label('Approved').classes('text-gray-600')
                
                with ui.card().classes('stats-card flex-1'):
                    ui.label('⏳').classes('text-4xl mb-2')
                    ui.label(str(stats['pending_count'])).classes('text-3xl font-bold text-orange-600')
                    ui.label('Pending').classes('text-gray-600')
            
            # Features Section
            with ui.column().classes('w-full max-w-6xl mx-auto px-8 py-16'):
                ui.label('Key Features').classes('text-3xl font-bold text-center mb-12 text-gray-800')
                
                with ui.row().classes('w-full gap-8'):
                    with ui.card().classes('flex-1 p-8 card-shadow'):
                        ui.label('➕').classes('text-4xl mb-4')
                        ui.label('Add Indents').classes('text-xl font-semibold mb-2')
                        ui.label('Easily add new budget indents with all necessary details').classes('text-gray-600')
                    
                    with ui.card().classes('flex-1 p-8 card-shadow'):
                        ui.label('✏️').classes('text-4xl mb-4')
                        ui.label('Edit & Update').classes('text-xl font-semibold mb-2')
                        ui.label('Modify existing indents with our intuitive interface').classes('text-gray-600')
                    
                    with ui.card().classes('flex-1 p-8 card-shadow'):
                        ui.label('🗑️').classes('text-4xl mb-4')
                        ui.label('Safe Deletion').classes('text-xl font-semibold mb-2')
                        ui.label('Delete indents with confirmation dialogs for safety').classes('text-gray-600')
    
    def get_stats(self) -> Dict[str, int]:
        """Get statistics for the dashboard"""
        indents = self.db.get_all_indents()
        total_indents = len(indents)
        total_value = sum(indent['indent_value'] for indent in indents)
        approved_count = len([i for i in indents if i['status'] == 'Approved'])
        pending_count = len([i for i in indents if i['status'] == 'Pending'])
        
        return {
            'total_indents': total_indents,
            'total_value': total_value,
            'approved_count': approved_count,
            'pending_count': pending_count
        }
    
    def show_add_indent_page(self):
        """Display the add indent form"""
        self.content_container.clear()
        
        with self.content_container:
            with ui.column().classes('w-full max-w-2xl mx-auto px-8 py-8'):
                with ui.card().classes('w-full p-8 card-shadow'):
                    ui.label('➕ Add New Indent').classes('text-2xl font-bold mb-6 text-gray-800')
                    
                    with ui.column().classes('w-full gap-4'):
                        self.indent_name_input = ui.input('Indent Name', placeholder='Enter indent name').classes('w-full')
                        self.indent_value_input = ui.number('Indent Value', placeholder='Enter amount', format='%.2f').classes('w-full')
                        self.indentor_name_input = ui.input('Indentor Name', placeholder='Enter indentor name').classes('w-full')
                        self.status_select = ui.select(
                            ['Pending', 'Approved', 'Rejected', 'Under Review'],
                            value='Pending',
                            label='Status'
                        ).classes('w-full')
                        
                        with ui.row().classes('w-full gap-4 mt-6'):
                            ui.button('💾 Save Indent', on_click=self.add_indent).classes('btn-primary flex-1')
                            ui.button('📊 View All Indents', on_click=self.show_indents_page).classes('btn-primary flex-1')
    
    def show_indents_page(self):
        """Display the indents table"""
        self.content_container.clear()
        
        with self.content_container:
            with ui.column().classes('w-full max-w-7xl mx-auto px-8 py-8'):
                with ui.row().classes('w-full items-center justify-between mb-6'):
                    ui.label('📊 Budget Indents').classes('text-2xl font-bold text-gray-800')
                    ui.button('➕ Add New Indent', on_click=self.show_add_indent_page).classes('btn-primary')
                
                with ui.card().classes('w-full p-6 card-shadow'):
                    self.refresh_grid()
    
    def refresh_grid(self):
        """Refresh the data grid"""
        if self.grid_element:
            self.grid_element.delete()
        
        indents_data = self.db.get_all_indents()
        
        if not indents_data:
            ui.label('No indents found. Add your first indent!').classes('text-center text-gray-500 py-8')
            return
        
        # Prepare data for AG Grid
        rows = []
        for indent in indents_data:
            rows.append({
                'id': indent['id'],
                'indent_name': indent['indent_name'],
                'indent_value': f"${indent['indent_value']:,.2f}",
                'indentor_name': indent['indentor_name'],
                'status': indent['status'],
                'created_at': indent['created_at'],
                'actions': 'Edit | Delete'
            })
        
        columns = [
            {'field': 'id', 'headerName': 'ID', 'width': 80},
            {'field': 'indent_name', 'headerName': 'Indent Name', 'width': 200},
            {'field': 'indent_value', 'headerName': 'Value', 'width': 120},
            {'field': 'indentor_name', 'headerName': 'Indentor', 'width': 180},
            {'field': 'status', 'headerName': 'Status', 'width': 120},
            {'field': 'created_at', 'headerName': 'Created', 'width': 180},
            {'field': 'actions', 'headerName': 'Actions', 'width': 150}
        ]
        
        self.grid_element = ui.aggrid({
            'columnDefs': columns,
            'rowData': rows,
            'rowSelection': 'single',
            'theme': 'ag-theme-alpine'
        }).classes('w-full h-96')
        
        # Add action buttons below the grid
        with ui.row().classes('w-full gap-4 mt-4'):
            ui.button('✏️ Edit Selected', on_click=self.edit_selected_indent).classes('btn-primary')
            ui.button('🗑️ Delete Selected', on_click=self.delete_selected_indent).classes('bg-red-500 text-white px-4 py-2 rounded-lg')
    
    def add_indent(self):
        """Add a new indent"""
        if not all([
            self.indent_name_input.value,
            self.indent_value_input.value is not None,
            self.indentor_name_input.value
        ]):
            ui.notify('Please fill in all required fields', type='negative')
            return
        
        indent = Indent(
            indent_name=self.indent_name_input.value,
            indent_value=float(self.indent_value_input.value),
            indentor_name=self.indentor_name_input.value,
            status=self.status_select.value
        )
        
        if self.db.add_indent(indent):
            ui.notify('Indent added successfully!', type='positive')
            # Clear form
            self.indent_name_input.value = ''
            self.indent_value_input.value = None
            self.indentor_name_input.value = ''
            self.status_select.value = 'Pending'
        else:
            ui.notify('Error adding indent', type='negative')
    
    def edit_selected_indent(self):
        """Edit the selected indent"""
        selected_rows = self.grid_element.selected_rows
        if not selected_rows:
            ui.notify('Please select an indent to edit', type='warning')
            return
        
        selected_id = selected_rows[0]['id']
        indents = self.db.get_all_indents()
        selected_indent = next((i for i in indents if i['id'] == selected_id), None)
        
        if not selected_indent:
            ui.notify('Indent not found', type='negative')
            return
        
        self.show_edit_dialog(selected_indent)
    
    def show_edit_dialog(self, indent_data):
        """Show edit dialog"""
        if self.edit_dialog:
            self.edit_dialog.close()
        
        with ui.dialog() as self.edit_dialog, ui.card().classes('w-96 p-6'):
            ui.label('✏️ Edit Indent').classes('text-xl font-bold mb-4')
            
            with ui.column().classes('w-full gap-4'):
                self.edit_indent_name_input = ui.input('Indent Name', value=indent_data['indent_name']).classes('w-full')
                self.edit_indent_value_input = ui.number('Indent Value', value=indent_data['indent_value'], format='%.2f').classes('w-full')
                self.edit_indentor_name_input = ui.input('Indentor Name', value=indent_data['indentor_name']).classes('w-full')
                self.edit_status_select = ui.select(
                    ['Pending', 'Approved', 'Rejected', 'Under Review'],
                    value=indent_data['status'],
                    label='Status'
                ).classes('w-full')
                
                with ui.row().classes('w-full gap-4 mt-6'):
                    ui.button('💾 Update', on_click=lambda: self.update_indent(indent_data['id'])).classes('btn-primary flex-1')
                    ui.button('❌ Cancel', on_click=self.edit_dialog.close).classes('bg-gray-500 text-white px-4 py-2 rounded-lg flex-1')
        
        self.edit_dialog.open()
    
    def update_indent(self, indent_id):
        """Update an indent"""
        if not all([
            self.edit_indent_name_input.value,
            self.edit_indent_value_input.value is not None,
            self.edit_indentor_name_input.value
        ]):
            ui.notify('Please fill in all required fields', type='negative')
            return
        
        indent = Indent(
            indent_name=self.edit_indent_name_input.value,
            indent_value=float(self.edit_indent_value_input.value),
            indentor_name=self.edit_indentor_name_input.value,
            status=self.edit_status_select.value
        )
        
        if self.db.update_indent(indent_id, indent):
            ui.notify('Indent updated successfully!', type='positive')
            self.edit_dialog.close()
            self.refresh_grid()
        else:
            ui.notify('Error updating indent', type='negative')
    
    def delete_selected_indent(self):
        """Delete the selected indent with confirmation"""
        selected_rows = self.grid_element.selected_rows
        if not selected_rows:
            ui.notify('Please select an indent to delete', type='warning')
            return
        
        selected_id = selected_rows[0]['id']
        selected_name = selected_rows[0]['indent_name']
        
        self.show_delete_confirmation(selected_id, selected_name)
    
    def show_delete_confirmation(self, indent_id, indent_name):
        """Show delete confirmation dialog"""
        if self.delete_dialog:
            self.delete_dialog.close()
        
        with ui.dialog() as self.delete_dialog, ui.card().classes('w-96 p-6'):
            ui.label('🗑️ Confirm Deletion').classes('text-xl font-bold mb-4 text-red-600')
            ui.label(f'Are you sure you want to delete the indent "{indent_name}"?').classes('mb-4')
            ui.label('This action cannot be undone.').classes('text-sm text-gray-600 mb-6')
            
            with ui.row().classes('w-full gap-4'):
                ui.button('🗑️ Yes, Delete', on_click=lambda: self.confirm_delete(indent_id)).classes('bg-red-500 text-white px-4 py-2 rounded-lg flex-1')
                ui.button('❌ Cancel', on_click=self.delete_dialog.close).classes('bg-gray-500 text-white px-4 py-2 rounded-lg flex-1')
        
        self.delete_dialog.open()
    
    def confirm_delete(self, indent_id):
        """Confirm and delete the indent"""
        if self.db.delete_indent(indent_id):
            ui.notify('Indent deleted successfully!', type='positive')
            self.delete_dialog.close()
            self.refresh_grid()
        else:
            ui.notify('Error deleting indent', type='negative')


# Initialize and run the application
if __name__ in {"__main__", "__mp_main__"}:
    app = BudgetManagementApp()
    ui.run(title="Budget Management System", dark=False, show=False)
