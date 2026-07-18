# Banking Web Application — Step-by-Step Implementation Guide

This guide follows the architecture in `IMPLEMENTATION_PLAN.md`. It describes implementation logic and sequencing only; it intentionally does not provide complete application code, database scripts, or API contracts.

## 1. Environment Setup

1. Confirm Python, pip, Node.js, and npm/npx are available from a new terminal session.
2. In the `BACKEND` folder, create and activate a Python virtual environment. Keep the virtual environment out of source control.
3. Install Flask and the project's test/development dependencies into that virtual environment. Record the selected dependencies in a dependency file so another developer can recreate the environment.
4. Create the Flask application entry point and development configuration. Keep configuration values such as the session secret and environment mode outside committed source files.
5. Establish the `FRONTEND` folder for templates/static presentation resources and the `BACKEND` folder for Flask application behavior. Configure Flask to serve the approved frontend resources.

## 2. Backend Implementation

### Create the Flask Application

1. Initialize a Flask application using an application-factory or similarly centralized startup pattern.
2. Separate configuration, routing, business logic, and database access so route handlers stay small and readable.
3. Add a startup path that initializes or verifies the local SQLite storage location.

### Routes and Controllers

1. Create routes for login, dashboard display, deposit submission, withdrawal submission, and logout.
2. Keep each route responsible for request handling and response selection only.
3. Delegate authentication and account actions to dedicated controllers or service functions.
4. Require an authenticated session before allowing access to the dashboard, balance, deposit, or withdrawal functionality.

### Services

1. Implement an authentication service that verifies the submitted customer credentials and returns only the customer identity needed by the session.
2. Implement an account service that retrieves the signed-in customer's account and current balance.
3. Implement a transaction service that validates deposits and withdrawals, updates the balance, and records the outcome as one consistent operation.
4. Ensure all balance calculations and authorization checks happen on the server, never only in the browser.

### Session Management and Error Handling

1. After successful login, store the minimum customer identity required in a server-protected Flask session.
2. Clear the session completely on logout.
3. Redirect unauthenticated visitors to login with an appropriate message.
4. Handle expected errors—invalid credentials, invalid amounts, insufficient balance, and unavailable records—with clear customer-friendly messages.
5. Log unexpected server failures without returning internal error details to the browser.

## 3. Frontend Implementation

### Login Page

1. Build a focused login form for the required customer credentials.
2. Display validation feedback returned by the backend and preserve safe user context when appropriate.
3. Do not expose account or transaction data on this page.

### Dashboard

1. Show the authenticated customer's account summary and current balance.
2. Provide navigation or action controls for deposit, withdrawal, and logout.
3. Display success and error messages consistently after any account action.

### Deposit and Withdrawal Forms

1. Provide separate, clearly labelled forms for deposit and withdrawal amounts.
2. Use suitable input controls and explain the accepted currency/amount format.
3. Submit forms to the corresponding protected backend route.
4. On completion, present the outcome and refreshed balance through the dashboard or a clear confirmation view.

### Bootstrap Layout

1. Use Bootstrap's responsive container, grid, form, navigation, alert, and button components.
2. Keep a consistent page header, readable spacing, visible labels, and keyboard-friendly form interactions.
3. Use Bootstrap feedback styles to distinguish errors, warnings, and successful transactions.

## 4. Integration Steps

### Connect Frontend to Application Actions

1. Map each frontend form or navigation control to its Flask route.
2. Pass user inputs from the browser to Flask through standard protected form submissions or the project's selected request approach.
3. Return backend validation results to the relevant page and render them using the common feedback pattern.
4. Confirm the displayed balance always comes from the latest server-side account state.

### Connect Flask to SQLite

1. Keep the SQLite database file under backend ownership and configure its path per environment.
2. Centralize connection handling and ensure connections are opened and closed safely per application request or approved lifecycle.
3. Access data through a dedicated repository/data-access layer rather than directly from templates or frontend resources.
4. Treat a balance change and its transaction record as one atomic database operation so partial updates cannot be shown as successful.

## 5. Validation Rules

### Login Validation

- Require all login fields before processing.
- Reject invalid credentials with a generic message that does not reveal which field was incorrect.
- Prevent protected actions when no valid customer session exists.

### Balance Validation

- Retrieve the current balance from SQLite immediately before processing an account action.
- Display the balance in a consistent currency format.
- Never accept a browser-provided balance as the source of truth.

### Deposit and Withdrawal Checks

- Require a numeric, positive amount.
- Reject zero, negative, malformed, or unreasonably formatted values.
- Permit deposits only when input is valid.
- Permit withdrawals only when the current balance is sufficient and the account belongs to the active customer.
- Record and display a clear result for accepted and rejected attempts, according to the project's chosen audit behavior.

## 6. Testing

### Unit Tests

- Test authentication decisions, session guard logic, amount validation, balance calculations, and insufficient-funds handling in isolation.
- Test services with controlled database/repository behavior so business rules can be verified independently of the UI.

### Integration Tests

- Test the complete login-to-dashboard path with a dedicated test database.
- Test successful and rejected deposits and withdrawals through Flask routes and persistence together.
- Confirm logout invalidates access to protected pages.
- Keep test data isolated from development data.

### Manual Testing Checklist

- Login with valid and invalid credentials.
- Verify unauthenticated dashboard access redirects to login.
- Confirm the initial and refreshed balance are shown correctly.
- Perform valid deposit and withdrawal actions.
- Attempt invalid, zero, negative, and over-balance withdrawals.
- Verify messages are understandable on desktop and mobile-width layouts.
- Log out and confirm the browser cannot reopen protected pages without logging in again.

## 7. Deployment

### Run Locally

1. Activate the backend virtual environment.
2. Set the development configuration and local SQLite path.
3. Start the Flask development server from the backend application entry point.
4. Open the local URL in a browser and complete the manual checklist using non-production data.

### Production Considerations

- Use a production WSGI server and a reverse proxy; do not expose Flask's development server publicly.
- Store secrets in environment-specific secret management, use HTTPS, and enable secure session settings.
- Add monitoring, error logging, backups, and a migration strategy before relying on persisted data.
- Reassess SQLite for concurrent or production banking-like workloads; use an appropriate managed database when scale, availability, and transaction requirements grow.
- Apply dependency updates, access controls, rate limiting, and regular security review before deployment.
