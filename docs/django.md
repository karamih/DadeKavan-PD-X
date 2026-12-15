# Django application

## Purpose

The Django application provides the human-facing user interface and owns user registration and authentication. The implemented scope is intentionally limited to:

1. User sign-up.
2. Login and logout.
3. Viewing the authenticated user's own profile.
4. Editing the authenticated user's own profile, including an optional profile photo.

The project does not add custom user groups, user levels, or a separate permission-management system. Django's built-in authentication and admin capabilities are used where appropriate.

## Application structure

```text
django/
├── apps/
│   └── accounts/
│       ├── migrations/
│       ├── static/accounts/css/style.css
│       ├── templates/accounts/
│       │   ├── login.html
│       │   ├── profile.html
│       │   ├── profile_edit.html
│       │   └── signup.html
│       ├── admin.py
│       ├── apps.py
│       ├── forms.py
│       ├── models.py
│       ├── tests.py
│       ├── urls.py
│       └── views.py
└── config/
    ├── settings.py
    ├── urls.py
    ├── asgi.py
    └── wsgi.py
```

The accounts app contains the custom user model, forms, views, URLs, templates, styles, and Django migrations. Project-wide configuration lives in `config/`.

## Custom user model

The project defines `accounts.User`, extending Django's `AbstractUser`. It retains the standard username and authentication fields and adds:

- a unique email address;
- an optional profile photo (`ImageField`);
- `created_at`;
- `updated_at`.

`AUTH_USER_MODEL` is configured as `accounts.User`. The model is managed by Django migrations.

## Forms and views

- `UserRegistrationForm` extends Django's user-creation form and collects the registration fields used by the application.
- `UserProfileForm` exposes the editable profile fields: first name, last name, email, and photo.
- Django's class-based authentication views handle login and logout.
- The profile detail and edit views require authentication and operate on the current request user. Users do not supply an arbitrary user ID to view or edit another account through these pages.

The main account routes are:

| Route | Purpose |
|---|---|
| `/accounts/login/` | Login |
| `/accounts/logout/` | Logout |
| `/accounts/signup/` | Registration |
| `/accounts/profile/` | View the current user's profile |
| `/accounts/profile/edit/` | Edit the current user's profile |

The project is deployed under the `/app/` prefix by Nginx, so the user-facing application is available at `http://localhost/app/` in the local containerized setup.

## Templates and styling

The account templates extend a shared `base.html` and use the accounts stylesheet at `static/accounts/css/style.css`. The login, registration, profile, and profile-edit screens have been styled as part of the implementation rather than left as unstyled HTML.

## Media handling

Profile photos are stored locally under Django's media directory. The configured media URL is `/app/media/`, and the media root is the Django media directory. Nginx serves this directory through a read-only mount.

FastAPI also mounts the Django media directory read-only so it can read a user's stored photo and return it through the photo API. Django remains responsible for accepting and storing uploads.

## Admin

The custom user model is registered with Django admin using a `UserAdmin` extension. The built-in admin is used rather than introducing custom role/group features.

## Database ownership

Django owns the `accounts_user` table and its authentication-related schema. Run Django's `manage.py migrate` to apply its migrations. FastAPI maps the columns it needs for read operations but does not create or migrate this table.
