# College Club Management System - Technical Documentation

## 📋 Table of Contents
- [Project Overview](#project-overview)
- [Technology Stack](#technology-stack)
- [Libraries and Frameworks](#libraries-and-frameworks)
- [Project Structure](#project-structure)
- [Database Models](#database-models)
- [Application Features](#application-features)
- [Setup and Installation](#setup-and-installation)

---

## 🎯 Project Overview

The **College Club Management System** is a comprehensive web application built to facilitate the management of college clubs, activities, and memberships. It provides role-based access control for administrators, club leaders, and members, enabling efficient organization and participation in college club activities.

### Key Capabilities
- User authentication with role-based permissions (Admin, Club Leader, Member)
- Club creation and management
- Activity/Event scheduling and participation
- Membership request approval workflow
- Leader assignment and management
- Profile management with image uploads

---

## 🛠️ Technology Stack

### Backend Framework
- **Django 5.1.6** - High-level Python web framework
  - Provides the Model-View-Template (MVT) architecture
  - Built-in admin interface
  - ORM (Object-Relational Mapping) for database operations
  - Security features (CSRF protection, authentication, etc.)

### Database
- **SQLite3** - Lightweight, file-based relational database
  - Ideal for development and small to medium-scale applications
  - Zero-configuration database engine
  - Located at: `db.sqlite3`

### Programming Language
- **Python** - Primary backend language
  - Used for all business logic, models, views, and forms

### Template Engine
- **Django Template Language (DTL)** - Built-in template system
  - Separates presentation logic from business logic
  - Provides template inheritance and reusable components

### Static & Media Files
- **Django Static Files** - For CSS, JavaScript, and images
- **Django Media Files** - For user-uploaded content (profile pictures, club logos, activity images)

---

## 📚 Libraries and Frameworks

### Core Django Components

#### 1. **Django Authentication System**
```python
from django.contrib.auth import login, logout
from django.contrib.auth.models import AbstractUser
from django.contrib.auth.decorators import login_required
```
- **Purpose**: User authentication, session management, and access control
- **Features Used**:
  - Custom User model extending `AbstractUser`
  - Login/logout functionality
  - Password validation
  - Permission decorators

#### 2. **Django Models & ORM**
```python
from django.db import models
```
- **Purpose**: Database abstraction layer
- **Features Used**:
  - Model definitions
  - Field types (CharField, TextField, ImageField, ForeignKey, etc.)
  - Model relationships (OneToMany, ManyToMany)
  - Query sets and database operations

#### 3. **Django Forms**
```python
from django.forms import ModelForm
```
- **Purpose**: Form generation, validation, and data handling
- **Features Used**:
  - ModelForm for automatic form generation from models
  - Custom form validation
  - File upload handling

#### 4. **Django Admin**
```python
from django.contrib import admin
```
- **Purpose**: Auto-generated administrative interface
- **Features Used**:
  - Model registration
  - Custom admin actions
  - Inline editing

#### 5. **Django Messages Framework**
```python
from django.contrib import messages
```
- **Purpose**: One-time notification messages to users
- **Usage**: Success messages, error notifications, info alerts

#### 6. **Django URLs and Views**
```python
from django.urls import path, include
from django.shortcuts import render, redirect, get_object_or_404
```
- **Purpose**: URL routing and request handling
- **Features Used**:
  - URL patterns
  - View functions
  - HTTP redirects
  - 404 error handling

#### 7. **Django Middleware**
- **SecurityMiddleware**: Security enhancements
- **SessionMiddleware**: Session management
- **CsrfViewMiddleware**: CSRF protection
- **AuthenticationMiddleware**: User authentication
- **MessageMiddleware**: Message handling
- **ClickjackingMiddleware**: Clickjacking protection

---

## 📁 Project Structure

```
college_club_management/
│
├── college_club_management/        # Main project configuration
│   ├── __init__.py
│   ├── settings.py                 # Project settings and configuration
│   ├── urls.py                     # Root URL configuration
│   ├── wsgi.py                     # WSGI configuration for deployment
│   └── asgi.py                     # ASGI configuration (async support)
│
├── accounts/                       # User authentication app
│   ├── migrations/                 # Database migration files
│   ├── __init__.py
│   ├── admin.py                    # Admin interface configuration
│   ├── apps.py                     # App configuration
│   ├── forms.py                    # User registration, login, profile forms
│   ├── models.py                   # Custom User model
│   ├── urls.py                     # Accounts URL patterns
│   ├── views.py                    # Authentication views
│   └── tests.py                    # Unit tests
│
├── clubs/                          # Club management app
│   ├── migrations/                 # Database migration files
│   ├── __init__.py
│   ├── admin.py                    # Admin interface for clubs
│   ├── apps.py                     # App configuration
│   ├── forms.py                    # Club and activity forms
│   ├── models.py                   # Club, Membership, Activity models
│   ├── urls.py                     # Clubs URL patterns
│   ├── views.py                    # Club and activity views
│   └── tests.py                    # Unit tests
│
├── templates/                      # HTML templates
│   ├── base.html                   # Base template with common structure
│   ├── accounts/
│   │   ├── login.html              # Login page
│   │   ├── register.html           # Registration page
│   │   ├── profile.html            # User profile page
│   │   └── edit_profile.html       # Profile editing page
│   └── clubs/
│       ├── home.html               # Landing page
│       ├── club_list.html          # List of all clubs
│       ├── club_detail.html        # Individual club details
│       ├── create_club.html        # Club creation form
│       ├── edit_club.html          # Club editing form
│       ├── activity_list.html      # List of activities
│       ├── activity_detail.html    # Activity details
│       ├── create_activity.html    # Activity creation form
│       ├── edit_activity.html      # Activity editing form
│       ├── leader_dashboard.html   # Club leader dashboard
│       ├── admin_dashboard.html    # Admin dashboard
│       └── manage_leaders.html     # Leader management page
│
├── static/                         # Static files (CSS, JS, images)
│   └── (currently empty - can add custom CSS/JS)
│
├── media/                          # User-uploaded files
│   ├── profile_pics/              # User profile pictures
│   ├── club_logos/                # Club logos
│   └── activity_images/           # Activity event images
│
├── db.sqlite3                      # SQLite database file
└── manage.py                       # Django management script
```

### Directory Breakdown

#### **college_club_management/** (Main Configuration)
- **settings.py**: Contains all project settings including:
  - Installed apps
  - Middleware configuration
  - Database settings
  - Static and media file configuration
  - Authentication settings
  - Template settings

#### **accounts/** (User Management App)
- Handles user registration, login, logout, and profile management
- Implements custom User model with role-based access
- Contains forms for user authentication and profile editing

#### **clubs/** (Club Management App)
- Core application for club and activity management
- Handles:
  - Club creation, editing, deletion
  - Membership requests and approvals
  - Activity creation and participation
  - Leader dashboards
  - Admin dashboards

#### **templates/** (HTML Templates)
- Uses Django Template Language (DTL)
- Implements template inheritance with `base.html`
- Organized by app (accounts, clubs)

#### **static/** (Static Assets)
- Directory for CSS, JavaScript, and static images
- Currently empty (using inline styles or CDN resources)

#### **media/** (User Uploads)
- Stores user-generated content
- Organized by content type (profile_pics, club_logos, activity_images)

---

## 🗄️ Database Models

### 1. **User Model** (`accounts/models.py`)
```python
Custom User extending AbstractUser
```
**Fields:**
- `username`, `email`, `password` (inherited from AbstractUser)
- `role`: CharField with choices (admin, leader, member)
- `phone`: Optional phone number
- `profile_picture`: ImageField for user avatar
- `bio`: Text field for user biography
- `student_id`: Student identification number
- `created_at`, `updated_at`: Timestamps

**Methods:**
- `is_club_leader()`: Check if user is a club leader
- `is_admin()`: Check if user is an admin

---

### 2. **Club Model** (`clubs/models.py`)
**Fields:**
- `name`: Club name
- `description`: Club description
- `logo`: ImageField for club logo
- `leader`: ForeignKey to User (club leader)
- `created_at`, `updated_at`: Timestamps
- `is_active`: Boolean status

**Methods:**
- `member_count()`: Returns count of approved members

**Relationships:**
- OneToMany with ClubMembership
- OneToMany with Activity
- ManyToOne with User (leader)

---

### 3. **ClubMembership Model** (`clubs/models.py`)
**Fields:**
- `user`: ForeignKey to User
- `club`: ForeignKey to Club
- `status`: CharField with choices (pending, approved, rejected)
- `joined_at`: DateTime when request was made
- `approved_at`: DateTime when approved

**Constraints:**
- Unique together on (user, club) - prevents duplicate memberships

---

### 4. **Activity Model** (`clubs/models.py`)
**Fields:**
- `club`: ForeignKey to Club
- `title`: Activity title
- `description`: Activity description
- `date`: DateTime for event
- `location`: Event location
- `max_participants`: Maximum number of participants (0 = unlimited)
- `image`: Optional activity image
- `created_by`: ForeignKey to User
- `created_at`, `updated_at`: Timestamps
- `is_active`: Boolean status

**Methods:**
- `participant_count()`: Count of registered participants
- `is_full()`: Check if activity reached max capacity
- `can_join(user)`: Check if user can join activity

---

### 5. **ActivityParticipant Model** (`clubs/models.py`)
**Fields:**
- `activity`: ForeignKey to Activity
- `user`: ForeignKey to User
- `registered_at`: DateTime of registration

**Constraints:**
- Unique together on (activity, user) - prevents duplicate registrations

---

## ✨ Application Features

### User Roles & Permissions

#### **Admin**
- Full access to all features
- Create, edit, and delete clubs
- Assign and remove club leaders
- Manage all users and memberships
- Access admin dashboard with system statistics

#### **Club Leader**
- Create and manage activities for their club
- Approve or reject membership requests
- Edit their club details
- Access leader dashboard
- View club statistics

#### **Member**
- Browse clubs and activities
- Request to join clubs
- Participate in activities
- View and edit own profile
- Leave clubs

### Core Functionality

#### **Authentication**
- User registration with email validation
- Login/logout functionality
- Password strength validation
- Session management
- Protected views with `@login_required` decorator

#### **Club Management**
- Club listing with search/filter
- Detailed club pages showing:
  - Members
  - Upcoming activities
  - Club information
- Join/leave functionality
- Membership approval workflow

#### **Activity Management**
- Activity listing with date filtering
- Activity details with participant list
- Registration for activities
- Capacity management
- Activity creation/editing for leaders

#### **Profile Management**
- View user profile with:
  - Club memberships
  - Activity participations
  - Personal information
- Edit profile information and picture
- Upload profile images

#### **Dashboard Views**
- **Admin Dashboard**: System overview, user statistics, all clubs
- **Leader Dashboard**: Club statistics, pending requests, recent activities
- **User Profile**: Personal memberships and participations

---

## 🚀 Setup and Installation

### Prerequisites
- Python 3.8 or higher
- pip (Python package manager)

### Installation Steps

1. **Install Django**
   ```bash
   pip install django==5.1.6
   ```

2. **Install Pillow** (for image handling)
   ```bash
   pip install Pillow
   ```

3. **Navigate to project directory**
   ```bash
   cd d:\projects\college club\college_club_management
   ```

4. **Run database migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Create superuser** (admin account)
   ```bash
   python manage.py createsuperuser
   ```

6. **Run development server**
   ```bash
   python manage.py runserver
   ```

7. **Access the application**
   - Main site: http://127.0.0.1:8000/
   - Admin panel: http://127.0.0.1:8000/admin/

### Required Dependencies
- **Django 5.1.6**: Web framework
- **Pillow**: Python Imaging Library for image uploads
- **Python 3.x**: Programming language runtime

### Configuration Notes

**settings.py key configurations:**
- `DEBUG = True`: Development mode (set to False in production)
- `AUTH_USER_MODEL = 'accounts.User'`: Custom user model
- `MEDIA_ROOT`: Directory for user uploads
- `STATIC_ROOT`: Directory for static files
- Database: SQLite3 (can be changed to PostgreSQL/MySQL for production)

---

## 🔒 Security Features

1. **CSRF Protection**: All forms protected against Cross-Site Request Forgery
2. **Password Validation**: Strong password requirements enforced
3. **Authentication**: Session-based authentication with Django's built-in system
4. **Permission Checks**: Role-based access control in views
5. **Middleware Security**: Multiple security middleware layers
6. **File Upload Validation**: Image uploads validated through Pillow

---

## 📝 URL Structure

### Accounts URLs (`/accounts/`)
- `/accounts/register/` - User registration
- `/accounts/login/` - User login
- `/accounts/logout/` - User logout
- `/accounts/profile/` - User profile
- `/accounts/edit-profile/` - Edit profile

### Clubs URLs (`/`)
- `/` - Home page
- `/clubs/` - Club listing
- `/clubs/<id>/` - Club details
- `/clubs/<id>/join/` - Join club
- `/clubs/<id>/leave/` - Leave club
- `/activities/` - Activity listing
- `/activities/<id>/` - Activity details
- `/activities/<id>/join/` - Join activity
- `/leader/dashboard/` - Leader dashboard
- `/admin-dashboard/` - Admin dashboard
- `/create-club/` - Create club (admin only)
- `/clubs/<id>/edit/` - Edit club

---

## 🎨 Frontend Technologies

Currently, the application uses:
- **HTML5**: Markup structure
- **Django Template Language**: Dynamic content rendering
- **CSS**: Styling (inline or can be expanded in static files)
- **Bootstrap** (optional): Can be integrated for responsive design

### Template Inheritance
All templates extend `base.html` which provides:
- Common navigation
- Header and footer
- Message display area
- Static file loading

---

## 📊 Database Schema Overview

```mermaid
erDiagram
    User ||--o{ ClubMembership : "has"
    User ||--o{ ActivityParticipant : "participates in"
    User ||--o{ Club : "leads"
    User ||--o{ Activity : "creates"
    Club ||--o{ ClubMembership : "has"
    Club ||--o{ Activity : "organizes"
    Activity ||--o{ ActivityParticipant : "has"
    
    User {
        int id
        string username
        string email
        string role
        string phone
        image profile_picture
        string student_id
    }
    
    Club {
        int id
        string name
        text description
        image logo
        int leader_id
        boolean is_active
    }
    
    ClubMembership {
        int id
        int user_id
        int club_id
        string status
        datetime joined_at
        datetime approved_at
    }
    
    Activity {
        int id
        int club_id
        string title
        text description
        datetime date
        string location
        int max_participants
        image image
        int created_by_id
    }
    
    ActivityParticipant {
        int id
        int activity_id
        int user_id
        datetime registered_at
    }
```

---

## 🔄 Development Workflow

1. **Model Changes**: Modify `models.py`
2. **Create Migrations**: `python manage.py makemigrations`
3. **Apply Migrations**: `python manage.py migrate`
4. **Update Views**: Modify view functions in `views.py`
5. **Create/Update Templates**: Edit HTML templates
6. **Update URLs**: Configure URL patterns in `urls.py`
7. **Test**: Run development server and test features

---

## 📌 Future Enhancements

Potential areas for expansion:
- REST API using Django REST Framework
- Real-time notifications using Django Channels
- Email notifications for events
- Advanced search and filtering
- Calendar integration
- Mobile app integration
- Export functionality (PDF reports)
- Payment integration for events
- Social features (comments, likes)

---

## 📖 Additional Resources

- **Django Documentation**: https://docs.djangoproject.com/
- **Python Documentation**: https://docs.python.org/
- **Django Tutorial**: https://docs.djangoproject.com/en/5.1/intro/tutorial01/

---

**Last Updated**: November 29, 2025  
**Django Version**: 5.1.6  
**Python Version**: 3.x
