#!/usr/bin/env python3
"""
DocMint Service Workflow Diagram Generator
Creates a visual representation of the system architecture
"""

import matplotlib.pyplot as plt
import matplotlib.patches as patches
from matplotlib.patches import FancyBboxPatch, ConnectionPatch
import numpy as np

def create_workflow_diagram():
    # Create figure and axis
    fig, ax = plt.subplots(1, 1, figsize=(16, 12))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis('off')
    
    # Define colors
    colors = {
        'client': '#E3F2FD',
        'api': '#FFF3E0',
        'service': '#F3E5F5',
        'repo': '#E8F5E8',
        'database': '#FFEBEE',
        'storage': '#F1F8E9',
        'auth': '#FFF8E1'
    }
    
    # Define components with positions
    components = {
        # Client Layer
        'Frontend Client': {'pos': (1, 9), 'color': colors['client'], 'size': (1.5, 0.6)},
        
        # API Gateway
        'FastAPI Application': {'pos': (5, 9), 'color': colors['api'], 'size': (2, 0.6)},
        
        # Authentication Layer
        'Auth Service': {'pos': (1, 7.5), 'color': colors['auth'], 'size': (1.5, 0.6)},
        'JWT Manager': {'pos': (3, 7.5), 'color': colors['auth'], 'size': (1.5, 0.6)},
        'Session Store': {'pos': (5, 7.5), 'color': colors['auth'], 'size': (1.5, 0.6)},
        
        # Service Layer
        'User Service': {'pos': (1, 6), 'color': colors['service'], 'size': (1.5, 0.6)},
        'Business Service': {'pos': (3, 6), 'color': colors['service'], 'size': (1.5, 0.6)},
        'Document Service': {'pos': (5, 6), 'color': colors['service'], 'size': (1.5, 0.6)},
        
        # Repository Layer
        'User Repository': {'pos': (1, 4.5), 'color': colors['repo'], 'size': (1.5, 0.6)},
        'Business Repository': {'pos': (3, 4.5), 'color': colors['repo'], 'size': (1.5, 0.6)},
        'Document Repository': {'pos': (5, 4.5), 'color': colors['repo'], 'size': (1.5, 0.6)},
        
        # Database Layer
        'PostgreSQL Database': {'pos': (3, 3), 'color': colors['database'], 'size': (2, 0.6)},
        
        # Storage Layer
        'MinIO Storage': {'pos': (7, 6), 'color': colors['storage'], 'size': (1.5, 0.6)},
    }
    
    # Draw components
    for name, config in components.items():
        x, y = config['pos']
        width, height = config['size']
        
        # Create rounded rectangle
        box = FancyBboxPatch(
            (x - width/2, y - height/2), width, height,
            boxstyle="round,pad=0.1",
            facecolor=config['color'],
            edgecolor='black',
            linewidth=1.5
        )
        ax.add_patch(box)
        
        # Add text
        ax.text(x, y, name, ha='center', va='center', fontsize=9, fontweight='bold')
    
    # Draw connections
    connections = [
        # Client to API
        ('Frontend Client', 'FastAPI Application'),
        
        # API to Services
        ('FastAPI Application', 'Auth Service'),
        ('FastAPI Application', 'User Service'),
        ('FastAPI Application', 'Business Service'),
        ('FastAPI Application', 'Document Service'),
        
        # Auth Service connections
        ('Auth Service', 'JWT Manager'),
        ('Auth Service', 'Session Store'),
        ('Auth Service', 'User Repository'),
        
        # Service to Repository connections
        ('User Service', 'User Repository'),
        ('Business Service', 'Business Repository'),
        ('Business Service', 'User Repository'),
        ('Document Service', 'Document Repository'),
        
        # Repository to Database
        ('User Repository', 'PostgreSQL Database'),
        ('Business Repository', 'PostgreSQL Database'),
        ('Document Repository', 'PostgreSQL Database'),
        
        # Services to Storage
        ('Document Service', 'MinIO Storage'),
        ('User Service', 'MinIO Storage'),
    ]
    
    # Draw arrows
    for start, end in connections:
        start_pos = components[start]['pos']
        end_pos = components[end]['pos']
        
        # Calculate arrow position
        dx = end_pos[0] - start_pos[0]
        dy = end_pos[1] - start_pos[1]
        
        # Normalize and scale
        length = np.sqrt(dx**2 + dy**2)
        if length > 0:
            dx = dx / length * 0.3
            dy = dy / length * 0.3
        
        arrow = ConnectionPatch(
            (start_pos[0] + dx, start_pos[1] + dy),
            (end_pos[0] - dx, end_pos[1] - dy),
            "data", "data",
            arrowstyle="->", shrinkA=5, shrinkB=5,
            mutation_scale=20, fc="black", ec="black",
            linewidth=1.5
        )
        ax.add_patch(arrow)
    
    # Add layer labels
    layer_labels = [
        ('Client Layer', 1, 9.8),
        ('API Gateway', 5, 9.8),
        ('Authentication Layer', 3, 8.2),
        ('Service Layer', 3, 6.7),
        ('Repository Layer', 3, 5.2),
        ('Database Layer', 3, 3.7),
        ('Storage Layer', 7, 6.7),
    ]
    
    for label, x, y in layer_labels:
        ax.text(x, y, label, ha='center', va='center', fontsize=10, 
                fontweight='bold', color='darkblue', 
                bbox=dict(boxstyle="round,pad=0.3", facecolor='lightblue', alpha=0.7))
    
    # Add title
    ax.text(5, 10.5, 'DocMint Service - System Architecture', 
            ha='center', va='center', fontsize=16, fontweight='bold')
    
    # Add legend
    legend_elements = [
        patches.Patch(color=colors['client'], label='Client Layer'),
        patches.Patch(color=colors['api'], label='API Gateway'),
        patches.Patch(color=colors['auth'], label='Authentication'),
        patches.Patch(color=colors['service'], label='Business Logic'),
        patches.Patch(color=colors['repo'], label='Data Access'),
        patches.Patch(color=colors['database'], label='Database'),
        patches.Patch(color=colors['storage'], label='File Storage'),
    ]
    
    ax.legend(handles=legend_elements, loc='upper right', bbox_to_anchor=(0.98, 0.98))
    
    plt.tight_layout()
    return fig

def create_data_flow_diagram():
    """Create a data flow diagram showing how data moves through the system"""
    fig, ax = plt.subplots(1, 1, figsize=(14, 10))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis('off')
    
    # Define colors
    colors = {
        'request': '#E8F5E8',
        'validation': '#FFF3E0',
        'auth': '#F3E5F5',
        'business': '#E3F2FD',
        'database': '#FFEBEE',
        'response': '#F1F8E9'
    }
    
    # Define flow steps
    flow_steps = [
        ('Client Request', 1, 9, colors['request']),
        ('Input Validation', 3, 9, colors['validation']),
        ('Authentication', 5, 9, colors['auth']),
        ('Business Logic', 7, 9, colors['business']),
        ('Database Operation', 9, 9, colors['database']),
        ('Response', 9, 7, colors['response']),
        ('Error Handling', 5, 7, colors['validation']),
        ('Logging', 3, 7, colors['request']),
    ]
    
    # Draw flow steps
    for i, (name, x, y, color) in enumerate(flow_steps):
        # Create box
        box = FancyBboxPatch(
            (x - 0.8, y - 0.3), 1.6, 0.6,
            boxstyle="round,pad=0.1",
            facecolor=color,
            edgecolor='black',
            linewidth=1.5
        )
        ax.add_patch(box)
        
        # Add text
        ax.text(x, y, name, ha='center', va='center', fontsize=8, fontweight='bold')
        
        # Add step number
        ax.text(x, y + 0.4, f'Step {i+1}', ha='center', va='center', fontsize=7, color='darkblue')
    
    # Draw flow arrows
    flow_sequence = [
        (0, 1), (1, 2), (2, 3), (3, 4), (4, 5),  # Main flow
        (2, 6), (6, 7),  # Error flow
    ]
    
    for start_idx, end_idx in flow_sequence:
        start_pos = (flow_steps[start_idx][1], flow_steps[start_idx][2])
        end_pos = (flow_steps[end_idx][1], flow_steps[end_idx][2])
        
        arrow = ConnectionPatch(
            start_pos, end_pos,
            "data", "data",
            arrowstyle="->", shrinkA=5, shrinkB=5,
            mutation_scale=20, fc="black", ec="black",
            linewidth=2
        )
        ax.add_patch(arrow)
    
    # Add title
    ax.text(5, 10.5, 'DocMint Service - Data Flow', 
            ha='center', va='center', fontsize=16, fontweight='bold')
    
    # Add description
    description = """
    Request Flow:
    1. Client sends request to API
    2. Input validation checks data format
    3. Authentication verifies user identity
    4. Business logic processes the request
    5. Database operation stores/retrieves data
    6. Response is sent back to client
    
    Error Flow:
    - Authentication errors → Error handling → Logging
    - Validation errors → Error handling → Logging
    - Business logic errors → Error handling → Logging
    """
    
    ax.text(5, 5, description, ha='center', va='center', fontsize=10,
            bbox=dict(boxstyle="round,pad=0.5", facecolor='lightgray', alpha=0.8))
    
    plt.tight_layout()
    return fig

def create_database_schema_diagram():
    """Create a database schema diagram"""
    fig, ax = plt.subplots(1, 1, figsize=(12, 10))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 10)
    ax.axis('off')
    
    # Define tables with positions and fields
    tables = {
        'USER': {
            'pos': (2, 8),
            'fields': ['user_id (PK)', 'email (UK)', 'password', 'username', 'full_name', 'phone', 'profile_pic_url', 'role', 'created_at', 'updated_at'],
            'color': '#E3F2FD'
        },
        'BUSINESS': {
            'pos': (6, 8),
            'fields': ['business_id (PK)', 'name', 'email (UK)', 'phone (UK)', 'user_id (FK)', 'industry_type', 'address', 'profile_pic_url', 'created_at', 'updated_at'],
            'color': '#FFF3E0'
        },
        'BUSINESS_USER': {
            'pos': (4, 5),
            'fields': ['business_user_id (PK)', 'user_id (FK)', 'business_id (FK)', 'role', 'created_at', 'updated_at'],
            'color': '#F3E5F5'
        },
        'DOCUMENT': {
            'pos': (4, 2),
            'fields': ['document_id (PK)', 'document_name', 'document_url', 'user_id (FK)', 'business_id (FK)', 'meta_data (JSON)', 'created_at', 'updated_at'],
            'color': '#E8F5E8'
        }
    }
    
    # Draw tables
    for table_name, config in tables.items():
        x, y = config['pos']
        fields = config['fields']
        color = config['color']
        
        # Calculate table size based on number of fields
        height = len(fields) * 0.3 + 0.6
        width = 2.5
        
        # Draw table box
        box = FancyBboxPatch(
            (x - width/2, y - height/2), width, height,
            boxstyle="round,pad=0.1",
            facecolor=color,
            edgecolor='black',
            linewidth=2
        )
        ax.add_patch(box)
        
        # Add table name
        ax.text(x, y + height/2 - 0.2, table_name, ha='center', va='center', 
                fontsize=12, fontweight='bold')
        
        # Add fields
        for i, field in enumerate(fields):
            field_y = y + height/2 - 0.5 - i * 0.3
            ax.text(x, field_y, field, ha='center', va='center', fontsize=8)
    
    # Draw relationships
    relationships = [
        ('USER', 'BUSINESS', '1:N', 'owns'),
        ('USER', 'BUSINESS_USER', '1:N', 'belongs_to'),
        ('BUSINESS', 'BUSINESS_USER', '1:N', 'has_users'),
        ('USER', 'DOCUMENT', '1:N', 'uploads'),
        ('BUSINESS', 'DOCUMENT', '1:N', 'owns'),
    ]
    
    for start_table, end_table, cardinality, relationship in relationships:
        start_pos = tables[start_table]['pos']
        end_pos = tables[end_table]['pos']
        
        # Draw relationship line
        arrow = ConnectionPatch(
            start_pos, end_pos,
            "data", "data",
            arrowstyle="<->", shrinkA=5, shrinkB=5,
            mutation_scale=20, fc="black", ec="black",
            linewidth=1.5
        )
        ax.add_patch(arrow)
        
        # Add relationship label
        mid_x = (start_pos[0] + end_pos[0]) / 2
        mid_y = (start_pos[1] + end_pos[1]) / 2
        ax.text(mid_x, mid_y, f'{cardinality}\n{relationship}', 
                ha='center', va='center', fontsize=8, 
                bbox=dict(boxstyle="round,pad=0.2", facecolor='white', alpha=0.8))
    
    # Add title
    ax.text(5, 10.5, 'DocMint Service - Database Schema', 
            ha='center', va='center', fontsize=16, fontweight='bold')
    
    # Add legend
    legend_elements = [
        patches.Patch(color='#E3F2FD', label='User Management'),
        patches.Patch(color='#FFF3E0', label='Business Management'),
        patches.Patch(color='#F3E5F5', label='Business-User Relationship'),
        patches.Patch(color='#E8F5E8', label='Document Management'),
    ]
    
    ax.legend(handles=legend_elements, loc='upper right', bbox_to_anchor=(0.98, 0.98))
    
    plt.tight_layout()
    return fig

def main():
    """Generate all workflow diagrams"""
    print("Generating DocMint Service workflow diagrams...")
    
    # Create system architecture diagram
    fig1 = create_workflow_diagram()
    fig1.savefig('docmint_system_architecture.png', dpi=300, bbox_inches='tight')
    print("✓ System architecture diagram saved as 'docmint_system_architecture.png'")
    
    # Create data flow diagram
    fig2 = create_data_flow_diagram()
    fig2.savefig('docmint_data_flow.png', dpi=300, bbox_inches='tight')
    print("✓ Data flow diagram saved as 'docmint_data_flow.png'")
    
    # Create database schema diagram
    fig3 = create_database_schema_diagram()
    fig3.savefig('docmint_database_schema.png', dpi=300, bbox_inches='tight')
    print("✓ Database schema diagram saved as 'docmint_database_schema.png'")
    
    print("\nAll diagrams generated successfully!")
    print("Files created:")
    print("- docmint_system_architecture.png")
    print("- docmint_data_flow.png") 
    print("- docmint_database_schema.png")
    print("\nYou can use these images in presentations, documentation, or README files.")

if __name__ == "__main__":
    main() 