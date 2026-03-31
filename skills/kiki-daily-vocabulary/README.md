# Kiki Daily Vocabulary

## Overview | 简介

This is an OpenClaw skill for Kiki's daily English vocabulary practice. It helps the agent teach new words, review old words, generate quizzes, and keep simple progress notes for parents.
这是一个给琪琪做日常英语单词练习的 OpenClaw Skill。它可以帮助代理教授新单词、复习旧单词、生成小测验，并为家长保留简洁的学习记录。

## What It Does | 功能

- Build a daily vocabulary list based on age, level, and theme.
- 根据年龄、水平和主题生成当天单词列表。
- Accept words that you send each time through channel text or by photo.
- 支持你每次通过 channel 文字或拍照发送单词。
- Record the date for every newly entered word.
- 为每一个新录入的单词记录录入日期。
- Check the recorded dates against a forgetting-curve review schedule.
- 根据遗忘曲线复习计划检查这些录入日期。
- Turn due words into review words automatically when their review date arrives.
- 一旦到达复习日期，自动把这些词转为复习词。
- Group words by meaning and connect already-recorded synonyms or near-synonyms.
- 按词义对单词进行归类，并连接已经收录的近义词和同义词。
- If a new word has no synonym yet, fetch one online and add it directly into the ledger.
- 如果新录入单词还没有同义词，就联网找一个并直接写入词库。
- Final email output includes part of speech, English meaning, synonyms or near-synonyms, memory hook, and example for each word.
- 最终邮件里每个单词都会包含词性、英文词义、同义词或近义词、Memory Hook 和 Example。
- Mix new words with review words to reduce forgetting.
- 混合新词和复习词，降低遗忘速度。
- Generate spelling, meaning, fill-in-the-blank, and sentence questions.
- 生成拼写、词义、填空和造句题。
- Produce a short parent summary after each session.
- 在每次练习后输出简短的家长总结。
- Suggest when to review weak words again.
- 给出薄弱词的下次复习时间建议。

## Folder Structure | 目录结构

- [SKILL.md](D:\lab\kiki_vocabulary\skills\kiki-daily-vocabulary\SKILL.md): Main OpenClaw skill instructions used by the agent.
- [SKILL.md](D:\lab\kiki_vocabulary\skills\kiki-daily-vocabulary\SKILL.md): OpenClaw 代理实际读取的主说明文件。
- [vocabulary_ledger.py](D:\lab\kiki_vocabulary\skills\kiki-daily-vocabulary\scripts\vocabulary_ledger.py): Script for recording words, filling synonyms, listing due reviews, and updating review results.
- [vocabulary_ledger.py](D:\lab\kiki_vocabulary\skills\kiki-daily-vocabulary\scripts\vocabulary_ledger.py): 用来记录单词、补全同义词、查询到期复习词、回写复习结果的脚本。
- [session-playbook.md](D:\lab\kiki_vocabulary\skills\kiki-daily-vocabulary\references\session-playbook.md): Ready-to-use lesson and quiz flow.
- [session-playbook.md](D:\lab\kiki_vocabulary\skills\kiki-daily-vocabulary\references\session-playbook.md): 可直接套用的课程和测验流程。
- [word-selection-rubric.md](D:\lab\kiki_vocabulary\skills\kiki-daily-vocabulary\references\word-selection-rubric.md): Guidance for picking words and difficulty.
- [word-selection-rubric.md](D:\lab\kiki_vocabulary\skills\kiki-daily-vocabulary\references\word-selection-rubric.md): 选词和调整难度的参考。
- [progress-log-template.md](D:\lab\kiki_vocabulary\skills\kiki-daily-vocabulary\assets\progress-log-template.md): Template for simple learning records.
- [progress-log-template.md](D:\lab\kiki_vocabulary\skills\kiki-daily-vocabulary\assets\progress-log-template.md): 简易学习记录模板。
- [review-schedule.md](D:\lab\kiki_vocabulary\skills\kiki-daily-vocabulary\references\review-schedule.md): Forgetting-curve review rules and stage updates.
- [review-schedule.md](D:\lab\kiki_vocabulary\skills\kiki-daily-vocabulary\references\review-schedule.md): 遗忘曲线复习规则和阶段更新说明。
- [semantic-linking.md](D:\lab\kiki_vocabulary\skills\kiki-daily-vocabulary\references\semantic-linking.md): Meaning-based grouping and synonym linking rules.
- [semantic-linking.md](D:\lab\kiki_vocabulary\skills\kiki-daily-vocabulary\references\semantic-linking.md): 基于词义分组和近义词关联的规则说明。
- [online-synonym-sourcing.md](D:\lab\kiki_vocabulary\skills\kiki-daily-vocabulary\references\online-synonym-sourcing.md): Rules for fetching and storing one online synonym.
- [online-synonym-sourcing.md](D:\lab\kiki_vocabulary\skills\kiki-daily-vocabulary\references\online-synonym-sourcing.md): 联网查找并保存一个同义词的规则说明。
- [vocabulary-ledger-template.csv](D:\lab\kiki_vocabulary\skills\kiki-daily-vocabulary\assets\vocabulary-ledger-template.csv): Persistent word ledger with recorded and next review dates.
- [vocabulary-ledger-template.csv](D:\lab\kiki_vocabulary\skills\kiki-daily-vocabulary\assets\vocabulary-ledger-template.csv): 带录入日期和下次复习日期的词库台账模板。

## Example Prompts | 示例提问

- Here are today's words in the channel: `apple, jump, happy`. Use `$kiki-daily-vocabulary` to teach them to Kiki.
- 我在 channel 里发了今天的单词：`apple, jump, happy`。使用 `$kiki-daily-vocabulary` 教琪琪背这几个词。
- I uploaded a photo of today's word list. Use `$kiki-daily-vocabulary` to read the words and turn them into practice.
- 我上传了一张今天单词表的照片。使用 `$kiki-daily-vocabulary` 识别这些单词并生成练习。
- Use `$kiki-daily-vocabulary` to create today's 5-word lesson for Kiki.
- 使用 `$kiki-daily-vocabulary` 为琪琪生成今天的 5 个单词练习。
- Use `$kiki-daily-vocabulary` to review the weak words from yesterday.
- 使用 `$kiki-daily-vocabulary` 复习琪琪昨天的薄弱词。
- Use `$kiki-daily-vocabulary` to make a bilingual vocabulary quiz about animals.
- 使用 `$kiki-daily-vocabulary` 生成一份关于动物主题的中英双语单词小测。

## Input Rules | 输入规则

- If you send text in the channel, the skill treats that text as today's source word list.
- 如果你通过 channel 发文字，Skill 会把这段文字视为当天的源单词列表。
- If you send a photo, the skill reads the visible words from the image and uses them for practice.
- 如果你发送照片，Skill 会从图片里读取可见单词并据此生成练习。
- If there is any uncertainty in the photo, the skill should mark the doubtful word and ask for confirmation.
- 如果照片中有识别不确定的词，Skill 应该标记出来并向你确认。
- If both text and photo are sent together, text takes priority unless you say the photo is the corrected version.
- 如果文字和照片同时提供，默认以文字为准；除非你说明照片才是修正版。

## Review Logic | 复习逻辑

- Every newly entered word gets a recorded date on the day it first appears.
- 每个新录入的单词在首次出现当天都会写入录入日期。
- The skill stores `first_recorded_date`, `last_practiced_date`, `next_review_date`, and `review_stage`.
- Skill 会记录 `first_recorded_date`、`last_practiced_date`、`next_review_date` 和 `review_stage`。
- A word becomes a review word when `next_review_date` is today or earlier.
- 当 `next_review_date` 等于今天或早于今天时，这个词就会变成复习词。
- The default review intervals are 1, 2, 4, 7, 15, and 30 days.
- 默认复习间隔是 1、2、4、7、15、30 天。
- If Kiki forgets a word, the skill should reset or lower its review stage and bring it back sooner.
- 如果琪琪忘记了某个词，Skill 应该重置或降低它的复习阶段，并更快地把它带回复习列表。

## Semantic Grouping | 词义归类

- Each recorded word should also store a `semantic_category`.
- 每个已收录单词还要记录一个 `semantic_category`。
- If a due review word has already-recorded synonyms or near-synonyms, the skill should output them together during review.
- 如果某个到期复习词已经有关联的同义词或近义词，Skill 在复习时要把它们一起输出。
- Synonyms are stronger matches; near-synonyms are similar words with slight differences.
- 同义词表示更接近的等义词；近义词表示意思相近但存在细微差别的词。
- Related words should come from the existing recorded vocabulary first.
- 相关词应优先从已经收录的词库中提取。

## Online Synonyms | 联网补同义词

- If a newly entered word does not already have a stored synonym, the skill should search a trusted online thesaurus for one.
- 如果新录入的单词还没有已保存的同义词，Skill 应该去可信的在线词典或同义词库里找一个。
- Prefer Cambridge Thesaurus or Merriam-Webster Thesaurus.
- 优先使用 Cambridge Thesaurus 或 Merriam-Webster Thesaurus。
- Only add one simple, child-friendly synonym automatically.
- 自动加入时只添加一个简单、适合孩子理解的同义词。
- Store the source name, source URL, and the date the synonym was added.
- 同时记录来源名称、来源链接和加入日期。

## Script Usage | 脚本用法

- Record new words:
- 录入新单词：

```powershell
py .\skills\kiki-daily-vocabulary\scripts\vocabulary_ledger.py `
  --ledger .\skills\kiki-daily-vocabulary\assets\vocabulary.csv `
  --date 2026-03-29 `
  record `
  --entry "happy=开心的" `
  --entry "jump=跳" `
  --source channel_text `
  --fetch-synonyms
```

- List due review words:
- 查看到期复习词：

```powershell
py .\skills\kiki-daily-vocabulary\scripts\vocabulary_ledger.py `
  --ledger .\skills\kiki-daily-vocabulary\assets\vocabulary.csv `
  --date 2026-03-29 `
  due
```

- Export a review bundle for markdown, email, or Jira:
- 导出成 markdown、电子邮件或 Jira 票据内容：

```powershell
py .\skills\kiki-daily-vocabulary\scripts\vocabulary_ledger.py `
  --ledger .\skills\kiki-daily-vocabulary\assets\vocabulary.csv `
  --date 2026-03-29 `
  export `
  --format email `
  --title "Kiki Daily Review"
```

- Save review results:
- 保存复习结果：

```powershell
py .\skills\kiki-daily-vocabulary\scripts\vocabulary_ledger.py `
  --ledger .\skills\kiki-daily-vocabulary\assets\vocabulary.csv `
  --date 2026-03-29 `
  review `
  --result "happy=good" `
  --result "jump=hard"
```

## Delivery Targets | 输出目标

- The review bundle is no longer tied to one checklist format.
- 复习内容不再绑定死在某一种清单格式上。
- The script can render the due review set as `json`, `markdown`, `email`, or `jira`.
- 脚本现在可以把到期复习集导出成 `json`、`markdown`、`email` 或 `jira`。
- That makes it easy to switch later from a normal list to an email or Jira ticket.
- 这样你之后从普通清单切换到电子邮件或 Jira ticket 会轻松很多。

## Email Format | 邮件格式

- In `email` export mode, every word includes:
- 在 `email` 导出模式下，每个单词都包含：
- `Part of Speech`
- `English Meaning`
- `Synonyms / Near-Synonyms`
- `Memory Hook`
- `Example`

## Notes | 说明

- `SKILL.md` is kept mainly in English to stay compatible with validator tooling.
- `SKILL.md` 主要保持英文，是为了兼容当前的校验工具。
- The README is bilingual so it is easier for you to read and maintain.
- README 使用中英文对照，方便你阅读和后续维护。
