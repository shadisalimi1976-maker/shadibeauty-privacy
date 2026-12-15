---
name: youtube-crosspost
description: Move Shadi Beauty Instagram content to YouTube safely - reels and stories as Shorts, photo/text/carousel posts as Community Post drafts - with a duplicate check and a one-item live test before any batch.
disable-model-invocation: true
---

# YouTube cross-post (skincare, @shadibeautyy)

Follow the "YouTube and Metricool publishing rule" in CLAUDE.md. This is the order.

## 1. Collect
- Reels: Make `claude_get_ig_reel_captions_by_id` / `tik_tok_via_claude_fetch_latest_ig_reels`.
- Stories: Make `claude_fetch_current_ig_stories_to_you_tube` only after step 3 approval.
- Carousels: Make `claude_list_ig_carousels`.

## 2. Duplicate check (always first)
- Run Make `claude_snapshot_yt_uploads_ig_media_dedupe_chec` and, for old reels,
  `claude_old_reels_backlog_vs_you_tube_audit_read`.
- Drop every item already on the channel. Never publish duplicates.

## 3. Write YouTube text (never copy the Instagram caption)
For each Short: title under 70 characters with the main search phrase first,
a 2 to 4 line description that opens with the viewer's problem, 3 to 5 hashtags
including #shorts. Run the text through `ig-human`, then the `brand-guard` agent.
Show Shadi the list and wait for her OK.

## 4. One-item live test
- Publish or schedule one item only (Metricool YouTube or the Make scenario).
- Confirm it on the channel itself: video id and status from YouTube. A finished
  Make run or a Metricool "scheduled" status is not proof.
- If it is not live, stop and report what failed.

## 5. Batch
Only after step 4 is confirmed. Space Shorts out (no more than 2 to 3 a day),
then re-run the duplicate check at the end and report: published, scheduled, skipped (why).

## Community Posts (photo, text, carousel)
Metricool and the YouTube API cannot publish them. Prepare the text and the images
and give them to Shadi to post in YouTube Studio > Posts. Never call one published
until she confirms.

Never move DMs or comments to YouTube.
