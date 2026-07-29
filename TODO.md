# TODO - Library Management System Improvements — COMPLETE ✅

## Step 1: Add `read_int` helper and JSON corruption handling
- [x] Add `read_int(prompt)` helper for robust integer input
- [x] Update `load_members` to catch `json.JSONDecodeError`
- [x] Update `load_borrow_records` to catch `json.JSONDecodeError`

## Step 2: Add input validation
- [x] Year validation (1450 to current year) in `add_book` and `update_book`
- [x] Email validation (`@` and `.`) in `register_member` and `update_member`
- [x] Duplicate email check in `register_member` and `update_member`

## Step 3: Implement Borrow/Return core functionality
- [x] Implement `borrow_book()` with availability check
- [x] Implement `return_book()` with fine calculation and double-return prevention
- [x] Implement `view_borrowed_books()` with live title lookup
- [x] Implement `view_borrow_history(filterable by member)`
- [x] Implement `library_statistics()`

## Step 4: Update mid-borrow edit handling
- [x] Warn when updating a borrowed book's title
- [x] Borrow display uses live title from book list (lookup by book_id)

## Step 5: Wire up main menu, wrap in try/except
- [x] Update main menu choices 3,4,5,6,7 to call real functions
- [x] Add borrow history as menu option 6, move stats to 7, save to 8, load to 9
- [x] Wrap menu operations in try/except for crash safety

## Step 6: Test end-to-end
- [x] Run the program and verify no startup crashes

