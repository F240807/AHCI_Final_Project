# EduTrack — Figma vs App Comparison (CS3014 Phase 4, Section 7.4)

Source of truth: the **Hi-Fi** page of the Phase 4 Figma file (1280 × 1024 desktop frames).
The app is a CustomTkinter desktop application, so it was aligned frame-by-frame with that page.

## 1. What was changed in the app to match Figma

| Area | Figma | Change made in the app |
| :--- | :--- | :--- |
| Sidebar navigation | Admin: 7 items, Teacher: 6, Parent: 6 (Settings for every role) | `NAV_ITEMS` in `app/config.py` now lists exactly the Figma items. Admin "Marks & Performance" opens Reports & Analytics, as in the Figma frame. Teacher and Parent got System Settings. |
| Sidebar header | Round blue logo + "EduTrack", outlined "<Role> Portal" pill | Rebuilt in `app/components/sidebar.py`; navy changed to the Figma navy `#152945`, width 256 px. |
| Top bar | Page title + subtitle, date chip only | Removed Tour, density, online/offline and role badges from `app/components/topbar.py`. |
| In-screen header | Not present (title lives in the top bar) | Removed the duplicate section title and the "HCI State Test Mode" bar from every screen. |
| Login | Brand panel + centred "Sign In" card | Removed feature bullets, footer, "Welcome Back" copy and the 1-click demo buttons. |
| Admin dashboard | 5 quick operations | Removed the "Interactive Tour" card. |
| Students / Teachers | One toolbar, no second search row | Removed the duplicate table search row; Teachers shows only "+ Add Teacher" (left), as in Figma. |
| Attendance (Teacher) | Class · Date · Load · All Absent · All Present · Save in one row | Merged the bulk buttons into the selector row; removed the extra search box. |
| Attendance (Parent) | Light-blue "Viewing Attendance For" banner | Banner restyled; search box removed. |
| Timetable | "Select View:" label left of the dropdown | Label order fixed; break column header made readable. |
| Settings | Three role versions (Admin editable, Teacher/Parent read-only school context) | `app/screens/settings.py` rebuilt per role with the Figma copy. Changes apply immediately with a toast (no Save button in Figma). |
| Profile | Hero card + two cards (contact info, password) | Removed the "Recent Account Audit Trail" card. |
| Typography | Inter, ramp 11 / 12 / 14 / 16 / 18 / 20 / 30 / 36 px | Inter (SIL OFL) is bundled in `assets/fonts/` and registered at start-up, so the app no longer falls back to the system font. `Fonts.SIZE_*` in `app/config.py` now follows the Figma ramp; KPI values use 30 px (admin) and 24 px (teacher, parent, reports) as in the frames. |
| Attendance (Teacher) status | Checkboxes | Status controls are now checkboxes, sharing one value per student so only one status can be ticked. |
| Error messages | Plain language (Section 5.3) | Login and error states no longer show technical codes like "Code 503". |

| Drill-down pages (PDF p42–45) | Class timetable, Attendance matrix, Class report, App-wide state previews | Added in `app/screens/class_views.py` and `app/screens/state_previews.py`, linked from the dashboard shortcuts (and F2 on sign-in). |
| Dialogs (PDF p25–33, 38–41, 49–65) | One dialog style for forms, confirmations, success and recovery messages | `app/components/dialog.py`; wired into Students, Teachers, Classes, Attendance, Marks, Parent dashboard, Reports, Sign-in and Sign-out. |

## 2. Remaining differences and why

| Screen | Difference between Figma and app | Reason | Fixed by Phase 5? |
| :--- | :--- | :--- | :--- |
| All | Icons are Unicode glyphs instead of the Figma icon set | CustomTkinter has no SVG icon support without extra assets | Yes — export PNG icons from Figma |
| Admin dashboard | Attendance-by-class and Action Required panels show live data; Figma shows their empty state | Figma frame shows the empty state; the app shows real data and falls back to the empty state | No (both states exist) |
| All | Tk only renders Regular and Bold, so Figma's Medium / SemiBold text shows as Regular / Bold | Tk font-weight limitation | No |
| Success dialogs | Figma: "Success · No live school record was changed." App: "Success · Saved to the school records on this computer." | The prototype only pretended to save; the app really writes to SQLite, so the message must say so (honest feedback) | No (intentional) |
| Class timetable | App adds a class picker next to the heading | Figma shows only Class 6-A; an admin needs to see every class | No (intentional) |
| Add student | Gender, email and status are not asked (design form has 3 fields); they can be set later | Matches the Figma form | No |
| Teacher · Marks | Most text in the Figma frame is underlined | No other frame uses underlined text, so the app keeps plain text for consistency (Golden Rule 1) | Fix in Figma |
| All | Empty / Loading / Error / Offline states are switched with Ctrl+1…5 | They are not shown on the Figma default frames; keeping them off-screen keeps the layout identical | No |
| Sidebar footer | Teacher name shows "Ustaz Bilal Ahmed" (Figma: "Bilal Ahmed") | Name comes from the database record | No |

## 3. How to reproduce the comparison screenshots

Run the app, sign in as each role and open each sidebar item. The Figma frames to compare against
are named `<Role> · <Screen>` on the Hi-Fi page (e.g. *Teacher · Attendance*).
