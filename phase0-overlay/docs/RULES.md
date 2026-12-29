# Product rules
Priority when sources disagree: this file > design-reference HTML > screenshots > PRODUCT_REFERENCE.md.

## Changes that override PRODUCT_REFERENCE.md
| Topic | Old | Now |
|---|---|---|
| Invite and package lifetime | 5 minutes / 24 hours | 1 hour for both |
| Joining | admin approval | link AND project code, then admin approval |
| Visitor | view and export | read and comment only, no export |
| Review choices | approve, reject, request changes | Merge and apply, Add as branch, Decline |
| Recovery | undecided | none |
| Platform | undecided | Android only, Kotlin + Compose |

## Projects
- P-01 Create a project: name, 4-digit code (own or generated with rolling digits), Personal mode by default.
- P-02 Code is unique on the phone. A code never grants access by itself.
- P-03 Main screen lists projects with their codes; search by name or code.
- P-04 Open by typing the code; wrong code shows an error.
- P-05 The + button above the tabs opens three equal capsules: Open with a code, New project, Join with a link.
- P-06 Long-press a project: Change code, Delete. Code also changes from the ••• menu inside the project.
- P-07 Pencil renames a project.
- P-08 Every destructive action asks for confirmation.
- P-09 Import a project ZIP (entry point: New project → Import a ZIP instead; never on the Export screen): validate, show size, resolve duplicate code, never overwrite silently.
- P-10 Export ZIP: choose categories and branches; check README.md, design.md, architecture.md, project-plan.md, requirements.md, testing.md (present, empty, missing). Never generate their content. Show size, then save or share.

## Content
- C-01 Files and folders: create, upload, rename, move, copy, delete, search; descriptions and tags.
- C-02 Library: notes, plans, prompts, designs, tests, contacts, workflows, AI model references, links, custom collections.
- C-03 Every item can be renamed and edited in the app.
- C-04 Editor: syntax colors, line numbers, find and replace, indentation, undo, redo, save, discard, unsaved-changes prompt.
- C-05 Preview text, code, Markdown, images, PDF; other types offer "Open with".
- C-06 Open with / share to external apps: show exactly which files; share a copy; handle no compatible app.
- C-07 Upload asks which widget it goes to. Files are copied into private app storage.
- C-08 Show storage used and large files; handle not enough space.

## Widgets
- W-01 Sizes small, medium, wide. W-02 Create a widget: name, size, contents. W-03 Edit an existing widget the same way.
- W-04 Long-press: all widgets shake in sync; drag to reorder; × removes; removed ones can be added back.
- W-05 A widget opens in place, with Close and Next; its items open the editor.
- W-06 Layout is saved per project and survives restart.

## Code entry
- C-09 The four digit reels/boxes on code screens always show exactly what is typed, at once, including repeated digits; generated codes roll and stop precisely on a digit. Code digits are always displayed as 0-9, including in Arabic UI. Typed Arabic-Indic digits (typed via keyboard/IME) are converted to 0-9. Keypad button labels follow the HTML.

## Accounts
- U-01 Username and password only; unique username; usernames cannot be changed. The create-account sheet has a primary Create account submit button. U-02 No password recovery; say so at sign-up.
- U-03 Sign-in screen warns: lost phone = shared projects can be resent by the group, solo projects are lost, export a ZIP.
- U-04 Session expiry, wrong password and validation errors have their own states. Sign out; list signed-in devices.

## Roles (enforced by the server, not only hidden in the app)
| ID | Action | Admin | Member | Visitor |
|---|---|---|---|---|
| R-01 | Read | yes | yes | yes |
| R-02 | Edit | yes | yes | no |
| R-03 | Push | applied to everyone at once | waits for review | no |
| R-04 | Merge / branch / decline | yes | no | no |
| R-05 | Comment | yes | yes | yes |
| R-06 | Invite, roles, remove members | yes | no | no |
- R-07 Several admins allowed. R-08 The last admin cannot leave or demote themselves.
- R-12 Roles belong to one shared project and are managed only in its Multi Project settings, never in app Settings. Each member row has three icons: admin (shield), member (person), visitor (eye). Tapping one expands that role's rules in place with Accept and Cancel; nothing changes before Accept. Only admins see the icons.
- R-09 If two admins decide one push, the first wins; the other is told.
- R-10 Admin deleting a shared project chooses: make another member admin, or remove all members. Offline phones are removed on reconnect; warn that exported copies cannot be recalled.
- R-11 A member can remove their own local copy of a shared project, from both the project screen and the long-press menu, always with confirmation. Label: "Remove my copy". Other members' copies are not deleted.

## Multi Project, invites
- M-01 Turning MP on registers the shared project on the server and gives a link. It does NOT upload the first package; the first package is packed, encrypted and uploaded only after an admin approves a join.
- M-02 Joining needs link + project code, checked on the server, 5 wrong tries lock the link. Then an admin approves or denies each request; nothing is uploaded to or downloadable by the joiner before approval. When approving, the admin can pick the joiner's role (Member preselected). States: waiting, approved, denied, expired.
- M-08 The 1-hour package lifetime starts when the package is uploaded after approval. An unanswered request expires with its link: if the link expires before approval, the request is dead, the admin and the joiner are told it expired, and the admin can send a new link.
- M-03 If the joiner already uses that code, they change theirs first.
- M-04 Link expires after 1 hour; expired, wrong and offline each have a screen.
- M-05 Only admins see or can use the MP switch. Turning MP off asks for confirmation, then stops sharing for everyone, cancels pending invites, pushes and packages, and keeps everyone's local copy.

- M-06 For admins, MP off: the MP switch is a single capsule with nothing under it. MP on: settings and sync rows appear under it. Non-admins never see the MP switch. History and Export stay in their own section.
- M-07 Push buttons and shared branches exist only when MP is on.

## Branches, push, review
- B-01 Members and admins can make local branches; they stay on the phone until pushed.
- B-02 A push from an old Main version is refused: update first.
- B-03 Updating never overwrites unpushed work; conflicts are shown.
- B-04 Review shows added, changed, deleted files, diffs, author, base version, conflicts.
- B-05 Conflicting files need a deliberate choice before merging.
- B-06 Declined work stays on the sender's phone; they keep or delete it.
- B-07 Every merge makes a new Main version; history is visible.

## Transfers and sync
- S-01 Work stays on phones. Supabase only holds temporary packages.
- S-12 No fixed project size limit. Large projects travel in chunks and are reassembled and verified on the receiving phone. Stay on Supabase's free plan (never pay or upgrade). Every uploaded chunk must be under 6 MB. Warn the user if a project or transfer will not fit Supabase Free limits (per-file size, storage capacity or monthly bandwidth). Check free space before downloading; each batch must fit the server's current per-file and storage limits.
- S-02 A package is deleted when every target has it, at the latest after 1 hour.
- S-03 A manifest (files, sizes, SHA-256, base and target version) is sent first.
- S-04 About 5 files per batch; very large files are split. A batch is deleted before the next is uploaded.
- S-05 Lost internet: tell the user, delete incomplete pieces, keep verified ones.
- S-06 Inbox entry expands with Retry, which fetches only what is missing.
- S-07 Apply only when everything is verified (all or nothing).
- S-08 Large transfer shows an expanding "may take a few minutes" notice.
- S-09 Missed update: notification, inbox entry, red dot and "Outdated" capsule, "Update now" asks any online member to resend.
- S-10 Allow-notifications button disappears once allowed. Sync on Wi-Fi only is respected.
- S-11 States shown: waiting, preparing, uploading, available, downloading, verifying, installing, delivered, acknowledged, failed, retry, offline, expired, republish required.

## Comments
- K-01 Syntax `#Widget[item - item] text -` ; a space then a dash ends a comment.
- K-02 Several comments in one message.
- K-03 `#` lists widgets; inside [ ] typing filters items; tap to choose.
- K-04 Space after a complete item name adds " - " for another item. ] closes.
- K-05 Refuse to send without items, text or ending dash.
- K-06 Admins see all, authors see their own; expand in place. Renamed or deleted items keep the comment and say so.

## Settings
- T-01 Theme, language, moving background, large text, high contrast, vibration.
- T-02 Notifications, app lock, confirm before sharing, Wi-Fi only, storage, external apps, profile, devices.
- T-03 Prototype-only switches ("Preview as", "Pretend no internet", "Pretend link expired") must NOT ship.

## Design and motion
- D-01 Black, white, gray; red only for danger, errors, unread dot, Outdated. No purple, no colored gradients.
- D-02 Colors, radius, shadows: copy the :root and CSS blocks of the HTML exactly.
- D-03 Font IBM Plex Sans, Sans Arabic, Mono. Title 31 semibold, body 15, small 13, tab 11.
- D-04 Cards 28 radius, sheets 38, buttons and inputs capsules, tiles 15. Touch target at least 44.
- D-05 Liquid glass: blur, higher saturation, light edge, soft shadow; tinted fallback without blur.
- D-06 Drifting background blobs (19 s and 25 s), can be switched off.
- D-07 Spring motion (.3,1.35,.5,1), 400–600 ms. Nothing just appears or disappears.
- D-08 Tab bubble slides to the chosen tab and keeps the last selected tab highlighted on sub-screens, matching the prototype. D-09 Theme/language change spreads from the tap.
- D-10 Screens zoom from the tapped element and shrink back. D-11 Details and notifications expand in place.
- D-12 Buttons press in and spring back; haptics: light tap, stronger on merge, delete, error.
- D-13 State changes show the top capsule. D-14 Reduce motion is honored.
- D-15 English and Arabic with full RTL; code, paths, links and codes stay left to right.
- D-16 Light and dark are both designed. D-17 Empty, loading, error and offline states for every screen.
- D-19 It must feel like a native app: no web tap highlight, no text selection on controls, no page overscroll, keyboard focus ring only for keyboard users.
- D-20 No flash, blink or double entrance. One transition per navigation. Opening, closing or switching a widget must not rebuild the screen. Only the changed thing animates.
- D-21 Smooth on the oldest phone: at least 95% of frames on time (measure with `adb shell dumpsys gfxinfo` or Macrobenchmark). Blur only on floating layers (tab bar, sheets, menus, capsules); never animate a blur filter; animate transform and opacity.
- D-18 Logo: tab shape with a branch that splits and returns.

## Not designed in the HTML yet
Design these in the same language, show the owner a screenshot and get a yes before building:
project search, folders, move/copy, tags, links, workflows, AI models, editor tools, previews, Open with, storage view, export category choice, review diff list, conflict resolution, roles settings screen, splash and welcome, role choice in the join-approval item, non-admin Sharing rows without the MP switch.

## Open questions (ask the owner before the related phase)
(Decided: admins approve joins; visitors cannot export; no project size limit; usernames cannot be changed; first package uploaded only after approval; role picked at approval with Member preselected.)
- Q-3 How is the encryption key shared? (Suggestion: inside the link, never stored on the server.)
- Q-5 What happens to a removed member's unpushed work?
