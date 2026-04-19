## ADDED Requirements

### Requirement: Single-page HTML interface
The system SHALL serve a self-contained HTML page that allows users to paste document text and extract data.

#### Scenario: Page loads successfully
- **WHEN** user navigates to `GET /` (or `/ui`)
- **THEN** system serves a complete HTML page that loads without external dependencies

#### Scenario: No build pipeline required
- **WHEN** server starts
- **THEN** the HTML page is available immediately without npm/webpack/build steps

### Requirement: Document input form
The interface SHALL provide a form for users to input document text.

#### Scenario: Text input area
- **WHEN** page loads
- **THEN** user sees a text area where they can paste document text

#### Scenario: Submit button
- **WHEN** page loads
- **THEN** user sees an "Extract" button to submit the document

#### Scenario: Input validation
- **WHEN** user clicks "Extract" without entering text
- **THEN** browser shows validation error "Please enter document text"
- **AND** extraction is not performed

### Requirement: Extraction results display
The interface SHALL display extraction results in a readable format.

#### Scenario: Successful extraction display
- **WHEN** extraction completes successfully
- **THEN** page displays the extraction result formatted as JSON or structured output
- **AND** previous results are replaced with new results

#### Scenario: Results visibility
- **WHEN** results are displayed
- **THEN** user can easily see the extracted data and understand what was extracted

### Requirement: Error handling in UI
The interface SHALL show appropriate error messages when extraction fails.

#### Scenario: Network error
- **WHEN** server is unreachable
- **THEN** page shows error message "Could not reach extraction service"

#### Scenario: Extraction failure
- **WHEN** extraction fails due to LLM error
- **THEN** page shows error message with reason (rate limit, service down, etc.)

#### Scenario: Invalid response
- **WHEN** server returns unexpected response format
- **THEN** page shows error message "Unexpected response from server"

### Requirement: User experience
The interface SHALL be usable by non-technical users without instructions.

#### Scenario: Clear flow
- **WHEN** user opens the page
- **THEN** the purpose is obvious: paste text → click button → see results

#### Scenario: Loading feedback
- **WHEN** extraction is in progress
- **THEN** page shows loading indicator (spinner or "Processing..." message)
- **AND** Extract button is disabled

#### Scenario: Copy functionality (optional)
- **WHEN** results are displayed
- **THEN** user can copy results to clipboard (optional feature)

### Requirement: No external dependencies
The HTML page SHALL not require external CSS frameworks, JavaScript libraries, or CDN resources.

#### Scenario: Works offline (after load)
- **WHEN** page is loaded
- **THEN** page styling and interactivity work without external resources
- **AND** CSS is inline or embedded in the HTML

#### Scenario: Basic styling
- **WHEN** page renders
- **THEN** layout is readable and functional
- **AND** no complex UI framework is used

### Requirement: Responsive layout
The interface SHALL work on different screen sizes.

#### Scenario: Desktop view
- **WHEN** page is viewed on desktop (1200px width)
- **THEN** layout uses full width efficiently

#### Scenario: Tablet/mobile view
- **WHEN** page is viewed on tablet (800px width)
- **THEN** layout is readable and functional
- **AND** text input remains accessible

### Requirement: Token transparency (optional)
The interface MAY display information about tokens used for the extraction.

#### Scenario: Token count display
- **WHEN** extraction completes
- **THEN** page MAY show "Tokens used: N" below results
