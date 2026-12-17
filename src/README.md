# Mergington High School Activities API

A super simple FastAPI application that allows students to view and sign up for extracurricular activities.

## Features

- View all available extracurricular activities
- Teacher login to sign up or unregister students
- Public read-only activity and participant lists

## Getting Started

1. Install the dependencies:

   ```
   pip install fastapi uvicorn
   ```

2. Configure teacher credentials and a session signing key in the server environment. Do not commit credentials to the repository. `SESSION_SECRET` must contain at least 32 characters. For local development, for example:

   ```sh
   export TEACHER_USERNAME=teacher
   export TEACHER_PASSWORD='set-a-local-password'
   export SESSION_SECRET="$(python -c 'import secrets; print(secrets.token_urlsafe(32))')"
   ```

   Set `SESSION_COOKIE_SECURE=true` when serving the application over HTTPS. Leave it unset for local HTTP development.

3. Run the application:

   ```
   uvicorn src.app:app --reload
   ```

4. Open your browser and go to:
   - API documentation: http://localhost:8000/docs
   - Alternative documentation: http://localhost:8000/redoc

## API Endpoints

| Method | Endpoint                                                          | Description                                                         |
| ------ | ----------------------------------------------------------------- | ------------------------------------------------------------------- |
| GET    | `/activities`                                                     | Get all activities and participant lists (public)                   |
| GET    | `/auth/me`                                                        | Check whether the current browser session is authenticated          |
| POST   | `/auth/login`                                                     | Sign in with the configured teacher username and password           |
| POST   | `/auth/logout`                                                    | End the current teacher session                                     |
| POST   | `/activities/{activity_name}/signup?email=student@mergington.edu` | Sign up a student (teacher session required)                         |
| DELETE | `/activities/{activity_name}/unregister?email=student@mergington.edu` | Unregister a student (teacher session required)                  |

Teacher sessions use a signed, HTTP-only, same-site cookie and expire after 12 hours. The signup and unregister endpoints enforce authentication on the server; hiding controls in the browser is not the security boundary.

## Data Model

The application uses a simple data model with meaningful identifiers:

1. **Activities** - Uses activity name as identifier:

   - Description
   - Schedule
   - Maximum number of participants allowed
   - List of student emails who are signed up

2. **Students** - Uses email as identifier:
   - Name
   - Grade level

All data is stored in memory, which means data will be reset when the server restarts.
