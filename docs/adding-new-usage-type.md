# Adding a New Usage Type to Immersio AI Service

**Version**: 1.0  
**Last Updated**: February 2026  
**Maintainer**: Immersio Development Team

---

## Table of Contents

1. [Overview](#overview)
2. [Finding and Following Existing Patterns](#finding-and-following-existing-patterns)
3. [Pre-Implementation Decisions](#pre-implementation-decisions)
4. [Step-by-Step Implementation Guide](#step-by-step-implementation-guide)
5. [Testing Your New Usage Type](#testing-your-new-usage-type)
6. [Common Patterns & Best Practices](#common-patterns--best-practices)
7. [File Reference Quick Guide](#file-reference-quick-guide)
8. [Examples from Existing Usage Types](#examples-from-existing-usage-types)
9. [Troubleshooting](#troubleshooting)
10. [Validation Checklist](#validation-checklist)

---

## Overview

Usage types define different course categories in the Immersio AI Service (e.g., COURSE, READING_COURSE, SKILLS_COURSE, SHORTS_COURSE). Each usage type may have different:

- **Prompt generation logic** - How AI prompts are structured
- **Activity types** - Which drills and exercises are supported
- **Dialog generation behavior** - How conversations are generated
- **Syllabus structure** - How course outlines are organized
- **Vocabulary handling** - How vocabulary is extracted and presented
- **Assessment methods** - How student work is evaluated

### Current Usage Types

As of this writing, the following usage types exist:

- `COURSE` - Standard conversation-based language courses
- `READING_COURSE` - Reading comprehension focused courses
- `SKILLS_COURSE` - Skills-based learning (non-language specific)
- `SHORTS_COURSE` - Short-form conversation courses
- `LESSON_EVALUATION` - Evaluation/assessment for standard courses
- `LESSON_EVALUATION_READING` - Evaluation for reading courses
- `LISTENING_PLACEMENT` - Listening placement tests
- `READING_PLACEMENT` - Reading placement tests
- `SPEAKING_PLACEMENT` - Speaking placement tests
- `LISTENING_LEARNING_EVALUATION` - Listening skill evaluations
- `SPEAKING_LEARNING_EVALUATION` - Speaking skill evaluations
- `READING_LEARNING_EVALUATION` - Reading skill evaluations
- `TEST_PREPARATION` - Test preparation courses

### Why Add a New Usage Type?

You might need a new usage type when:

- Launching a new product or course format
- Supporting a fundamentally different learning methodology
- Implementing specialized content (e.g., business English, medical terminology)
- Creating hybrid or experimental course types
- Serving a new market segment with unique requirements

---

## Finding and Following Existing Patterns

### ⭐ Before You Write Any Code

**There are almost always exemplars in the codebase for the patterns you need to implement.** Your first task is to find and understand them.

Do **not** start building new functionality in isolation. Instead:

1. **Identify similar usage types** - Look at the list of existing usage types above. Which ones are closest to what you're building?

2. **Study their implementations** - Examine how similar usage types are implemented across the codebase:
   - How are they registered in `usage_type_mapping`?
   - What prompt templates do they use?
   - How do they handle dialog generation, vocabulary, and assessment?
   - What activity types do they support?

3. **Find and read exemplar code** - Use these techniques:
   - Search for your target usage type name (e.g., `READING_COURSE`) in the codebase
   - Examine how it's conditionally used in functions and classes
   - Look at its prompt templates and configuration files
   - Review any test files that cover your exemplar

4. **Adapt, don't reinvent** - Most new usage types will:
   - Reuse existing prompt templates or make minimal modifications
   - Follow the same registration pattern as similar types
   - Leverage existing dialog generation and assessment logic
   - Share activity type definitions with related types

### Key Files to Search

When looking for exemplars, start with these locations:

- **Usage type mappings**: `immersio_ai_service/config/usage_type_mapping.py`
- **Prompt templates**: `immersio_ai_service/prompts/` (look for files matching your exemplar's name)
- **Dialog generation**: `immersio_ai_service/services/dialog_generation/` (check how similar types generate dialogs)
- **Vocabulary handling**: `immersio_ai_service/services/vocabulary/` (see how exemplars extract vocabulary)
- **Tests**: `tests/` (search for test files covering similar usage types)

### Search Strategy

Use grep or your IDE's search to find patterns:

```bash
# Find all references to your exemplar usage type
grep -r "READING_COURSE" immersio_ai_service/

# Find conditional logic based on usage type
grep -r "if usage_type ==" immersio_ai_service/

# Find prompt template files
find immersio_ai_service/prompts -name "*reading*"
```

### Why This Matters

- **Consistency**: The codebase has evolved patterns that work. Following them ensures your implementation integrates seamlessly.
- **Speed**: Understanding existing implementations prevents redundant work and rework.
- **Maintainability**: Code that follows established patterns is easier for other developers to understand and modify.
- **Fewer bugs**: Exemplars have been tested and refined; leveraging them reduces the surface area for bugs.

### ⚠️ Critical: Dangers of AI-Generated Code Without Exemplars

**This section exists because AI-generated code, even when based on exemplars, frequently violates this pattern and introduces subtle, hard-to-debug errors.**

Real example from the codebase: `pronunciation_activity_services.py` was AI-generated without carefully following the exemplar pattern (`conversation_activity_services.py`) and contains:

1. **Wrong method signatures**: Calls like `handle_drills_for_vocabulary(vocab_chunk, request_dto, dialog_dto, drill_type, lesson_position, lesson_flow_group)` when the correct signature is `handle_drills_for_vocabulary(vocabularies=..., request_dto=..., drill_type=..., prompt_type=..., item_count=...)` — missing critical named parameters like `prompt_type` and `item_count`.

2. **Wrong argument types**: Uses plain dicts `args = {'lesson_position': ..., 'vocab_chunk': ...}` instead of the proper `_ActivityProcessingArgs` dataclass, then manually unpacks them instead of passing the object directly.

3. **Incorrect parameter order**: Invokes `PostDialogUtils.generate_lesson_inputs_response(request_dto, dialog_dto, lesson_position, lesson_flow_group)` when the correct signature is `generate_lesson_inputs_response(request_dto, lesson_position, lesson_flow_group, vocab_chunk, webhook_url)`.

4. **Missing or wrong named arguments**: Methods like `handle_drills_for_dialog(request_dto, dialog_dto, ...)` lack the required `lines=` parameter and use wrong arg order entirely.

5. **Improper error handling and logging**: Uses `print()` instead of `DebugUtils.logger`.

**How to avoid this:**

- ✅ **Copy from the exemplar, then modify** - Don't generate from scratch. Take a working implementation and make targeted changes.
- ✅ **Match method signatures exactly** - When you copy a service method call, verify every parameter name and order against the actual method definition.
- ✅ **Use the dataclass types** - If the exemplar uses `_ActivityProcessingArgs`, use it too. Don't replace with dicts.
- ✅ **Run tests immediately** - Test your code as soon as it compiles. AI-generated code often passes linting but fails at runtime due to wrong method signatures.
- ✅ **Manual code review** - Have a human verify that every service method call matches the actual method definition in the implementation.

**What went wrong in `pronunciation_activity_services.py`:**
- It was generated "based on the pattern" but without actually copying from the working exemplar
- The developer didn't verify that service method calls matched their actual signatures
- Tests likely weren't run early enough to catch the runtime errors

---

## Pre-Implementation Decisions

**⚠️ STOP: Answer these questions BEFORE you start coding**

Making these decisions upfront will save significant rework and ensure consistency. Review these with your team and document the answers.

---

### Decision 1: Usage Type Identity

**Question**: What is the official name of your new usage type?

**Requirements**:
- Use `UPPER_SNAKE_CASE` format
- Be descriptive but concise (2-3 words max)
- Avoid abbreviations unless universally understood
- Consider future expansion (don't paint yourself into a corner)

**Examples**:
- ✅ `VIDEO_COURSE` - Clear, descriptive
- ✅ `GRAMMAR_INTENSIVE` - Specific purpose
- ✅ `BUSINESS_ENGLISH` - Identifies target domain
- ❌ `NEW_TYPE` - Too generic
- ❌ `VID_CRS` - Unclear abbreviations
- ❌ `VIDEO_COURSE_WITH_INTERACTIVE_EXERCISES` - Too long

**Your Answer**: `___________________`

---

### Decision 2: Behavioral Classification

**Question**: How does your usage type relate to existing types?

Choose the option that best describes your new type:

#### Option A: Completely Unique Behavior
- ✅ Choose this if: Prompts, activities, and logic are fundamentally different
- 📝 Example: `SKILLS_COURSE` - Completely different from language courses
- 🎯 Implementation impact: HIGH - Create new prompt utilities, services, possibly new endpoints

#### Option B: Minor Variation of Existing Type
- ✅ Choose this if: 80%+ behavior is shared, just a few tweaks needed
- 📝 Example: `SHORTS_COURSE` - Similar to COURSE but shorter format
- 🎯 Implementation impact: LOW - Add to existing utility methods, minor prompt adjustments

#### Option C: Hybrid/Mix of Multiple Types
- ✅ Choose this if: Combines behaviors from 2+ existing types
- 📝 Example: A reading course with skills-based assessments
- 🎯 Implementation impact: MEDIUM - Selective use of existing utilities, some new logic

#### Option D: Evolution of Existing Type
- ✅ Choose this if: Enhanced version of an existing type (should this replace the old one?)
- 📝 Example: `COURSE_V2` with AI improvements
- 🎯 Implementation impact: VARIES - Consider migration strategy for existing courses

**Your Answer**: `Option ___ : ___________________`

**Follow-up**: If Option B, which existing type is it most similar to? `___________________`

---

### Decision 3: Grouping Strategy

**Question**: Should your usage type be included in existing utility methods?

For each existing utility, decide if your new type should be included:

| Utility Method | Include New Type? | Reasoning |
|----------------|-------------------|-----------|
| `is_language_course()` | ☐ Yes ☐ No | Currently: COURSE, READING_COURSE, SHORTS_COURSE |
| `is_language_course_or_eval()` | ☐ Yes ☐ No | Currently: Above + LESSON_EVALUATION types |
| `is_conversation_course()` | ☐ Yes ☐ No | Currently: COURSE, SHORTS_COURSE |
| `is_conversation_course_or_eval()` | ☐ Yes ☐ No | Currently: COURSE, LESSON_EVALUATION, SHORTS_COURSE |

**New utility methods needed**:
```
☐ is_[your_usage_type]() - Standalone check
☐ is_[your_usage_type]_or_similar() - Grouped check with related types
☐ Other: ___________________
```

---

### Decision 4: Supported Activities

**Question**: Which drill/activity types will your usage type support?

Check all that apply:

```
☐ Multiple Choice (Vocabulary)
☐ Multiple Choice (Dialog)
☐ Listening Multiple Choice
☐ Flash Cards (Syntax)
☐ Flash Cards (Vocabulary)
☐ True/False (Reading)
☐ True/False (Dialog)
☐ Spoken Answer
☐ Spoken Expected Answer
☐ Speaking Analyzer
☐ Drag and Drop
☐ Drag the Words
☐ Matching
☐ Fill in the Blank
☐ Short Answer
☐ Custom Activity: ___________________
```

**For each checked activity**: Does it need custom prompts or can it use existing ones?

| Activity | Custom Prompts Needed? | Reasoning |
|----------|------------------------|-----------|
| ___________ | ☐ Yes ☐ No | ___________ |
| ___________ | ☐ Yes ☐ No | ___________ |

---

### Decision 5: Dialog Generation

**Question**: Does your usage type generate dialogs/conversations?

```
☐ Yes - Generates dialogs like COURSE/SHORTS_COURSE
☐ No - Does not include conversational elements
☐ Partial - Some lessons have dialogs, others don't
```

**If Yes or Partial**:

1. Can it use existing dialog prompts? `☐ Yes ☐ No`
2. Does it need specialized dialog structure? `☐ Yes ☐ No`
3. How many speakers per dialog? `___________________`
4. Average dialog length: `☐ Short (3-5 turns) ☐ Medium (6-10 turns) ☐ Long (11+ turns)`
5. Dialog complexity level: `☐ Simple ☐ Moderate ☐ Advanced`

**Prompt utilities needed**:
```
☐ Create apps/ai/prompts/prompt_utils_[usage_type]_dialog.py
☐ Extend existing PromptUtilsDialog
☐ No changes needed
```

---

### Decision 6: Vocabulary Handling

**Question**: How should vocabulary be extracted and presented?

```
☐ Standard extraction (same as COURSE)
☐ Enhanced extraction (more context/examples)
☐ Simplified extraction (fewer details)
☐ Domain-specific extraction (e.g., technical terms only)
☐ No vocabulary extraction needed
```

**If custom extraction needed**:

1. What metadata is needed per vocabulary item? `___________________`
2. Should vocabulary be grouped/categorized? `☐ Yes ☐ No`
3. If yes, by what criteria? `___________________`
4. Frequency threshold for inclusion? `☐ All words ☐ Common only ☐ Rare only ☐ Custom`

---

### Decision 7: Syllabus Generation

**Question**: How should the course syllabus/outline be structured?

```
☐ Standard structure (like COURSE)
☐ Reading-focused structure (like READING_COURSE)
☐ Skills-based structure (like SKILLS_COURSE)
☐ Custom structure (describe below)
```

**Syllabus requirements**:

1. Typical number of lessons: `___________________`
2. Lesson progression strategy:
   ```
   ☐ Linear (A → B → C)
   ☐ Branching (A → B or C)
   ☐ Spiral (revisit topics at higher levels)
   ☐ Modular (any order)
   ```
3. Prerequisites between lessons? `☐ Yes ☐ No`
4. Adaptive difficulty? `☐ Yes ☐ No`

**Prompt utilities needed**:
```
☐ Create build_prompt_generate_[usage_type]_syllabus() in prompt_utils_syllabus.py
☐ Use existing syllabus generation
```

---

### Decision 8: Assessment & Evaluation

**Question**: How should student work be assessed?

```
☐ Automated grading only
☐ Human review required
☐ Mixed (automated + optional human review)
☐ Peer review
☐ Self-assessment
```

**Evaluation criteria**:

1. Grading factors (check all that apply):
   ```
   ☐ Grammar correctness
   ☐ Vocabulary usage
   ☐ Pronunciation
   ☐ Fluency
   ☐ Content accuracy
   ☐ Cultural appropriateness
   ☐ Other: ___________________
   ```

2. Scoring scale:
   ```
   ☐ Pass/Fail
   ☐ Letter grades (A-F)
   ☐ Percentage (0-100)
   ☐ Proficiency levels (A1-C2)
   ☐ Custom scale: ___________________
   ```

3. Feedback detail level:
   ```
   ☐ Minimal (correct/incorrect only)
   ☐ Standard (brief explanation)
   ☐ Detailed (full analysis with examples)
   ```

---

### Decision 9: Course Planner Integration

**Question**: Should this usage type integrate with the Course Planner?

The Course Planner helps instructors/admins create structured course content.

```
☐ Yes - Full integration (generate lessons, tests, PDFs)
☐ Partial - Some features only (specify below)
☐ No - Not applicable
```

**If Yes or Partial**:

1. Which planner features are needed?
   ```
   ☐ Lesson content generation
   ☐ Classroom test generation
   ☐ PDF export
   ☐ Lesson test generation
   ☐ Progress tracking
   ```

2. Template requirements:
   ```
   ☐ Use existing templates
   ☐ Need custom templates (describe below)
   ```

3. PDF generation specifics:
   ```
   ☐ Standard format
   ☐ Custom layout needed
   ```

**Services to update**:
```
☐ apps/ai/services/course_planner_service.py
☐ apps/ai/services/course_planner_dialog_services.py
☐ apps/ai/services/course_planner_pdf_services.py
☐ Create new: apps/ai/services/course_planner_[usage_type]_services.py
```

---

### Decision 10: AI Provider & Model Selection

**Question**: Which AI provider and models should be used?

Current providers: OpenAI, Anthropic (Claude), Google Gemini

**Content Generation**:
```
☐ OpenAI GPT-4
☐ OpenAI GPT-3.5
☐ Anthropic Claude (Sonnet/Opus)
☐ Google Gemini
☐ Let system auto-select based on task
```

**Reasoning**: `___________________`

**Image Generation** (if applicable):
```
☐ DALL-E
☐ Stable Diffusion
☐ Other: ___________________
☐ Not needed
```

**Voice Generation** (if applicable):
```
☐ OpenAI TTS
☐ Google TTS
☐ Eleven Labs
☐ Other: ___________________
☐ Not needed
```

---

### Decision 11: Prompt Engineering Approach

**Question**: What prompt engineering strategy will you use?

```
☐ Zero-shot prompting (minimal examples)
☐ Few-shot prompting (include examples)
☐ Chain-of-thought prompting (step-by-step reasoning)
☐ Template-based (fill-in-the-blank style)
☐ Hybrid approach
```

**Prompt complexity**:
```
☐ Simple (1-2 paragraph instructions)
☐ Moderate (multiple sections, 3-5 paragraphs)
☐ Complex (detailed specifications, multiple constraints)
```

**JSON response format**:
```
☐ Simple flat structure
☐ Nested objects
☐ Arrays of objects
☐ Mixed structures
```

**Provide a sample JSON response schema**: (add to a separate file if complex)

```json
{
  // Add your expected response structure here
}
```

---

### Decision 12: Internationalization (i18n)

**Question**: How should this usage type handle multiple languages?

**Instructional language support**:
```
☐ English only
☐ Multiple languages (list supported languages):
   ___________________
```

**Target language support** (language being learned):
```
☐ All languages supported by existing types
☐ Subset of languages (list):
   ___________________
☐ Single language only: ___________________
```

**Locale-specific considerations**:
```
☐ Right-to-left (RTL) text support needed
☐ Special character handling (e.g., Chinese, Arabic, Cyrillic)
☐ Cultural customization per locale
☐ None - standard handling is fine
```

---

### Decision 13: Media & Assets

**Question**: What types of media assets does this usage type require?

Check all that apply:

**Images**:
```
☐ AI-generated images
☐ Stock photos
☐ User-uploaded images
☐ Illustrations/diagrams
☐ Screenshots
☐ None
```

**Audio**:
```
☐ AI-generated speech (TTS)
☐ Native speaker recordings
☐ Sound effects
☐ Background music
☐ None
```

**Video**:
```
☐ Short clips (< 2 min)
☐ Standard lessons (2-10 min)
☐ Long-form content (> 10 min)
☐ User-generated content
☐ None
```

**Documents**:
```
☐ PDF worksheets
☐ Downloadable exercises
☐ Certificates
☐ Progress reports
☐ None
```

**Storage considerations**:
```
Estimated media size per lesson: ___________________
Expected total courses using this type: ___________________
CDN requirements: ☐ Yes ☐ No
```

---

### Decision 14: Performance & Scalability

**Question**: What are the performance requirements?

**Generation time expectations**:
```
Syllabus generation: ☐ < 30s ☐ < 1min ☐ < 5min ☐ Don't care
Lesson content generation: ☐ < 1min ☐ < 5min ☐ < 10min ☐ Don't care
Activity generation: ☐ < 10s ☐ < 30s ☐ < 1min ☐ Don't care
```

**Concurrent usage**:
```
Expected simultaneous users: ___________________
Peak load scenario: ___________________
```

**Caching strategy**:
```
☐ Cache generated content aggressively
☐ Cache selectively (prompts only)
☐ Regenerate on demand
☐ Hybrid approach
```

**Rate limiting**:
```
☐ Apply strict limits (prevent abuse)
☐ Standard limits (balanced)
☐ Relaxed limits (priority users)
```

---

### Decision 15: Backward Compatibility

**Question**: Does this usage type affect existing functionality?

```
☐ Completely independent - no impact on existing types
☐ Extends existing types - should be backward compatible
☐ Replaces existing type - migration plan needed
☐ Modifies shared components - regression testing required
```

**If migration is needed**:

1. Existing courses to migrate: `___________________`
2. Migration strategy:
   ```
   ☐ One-time batch migration
   ☐ Gradual rollout
   ☐ Opt-in basis
   ☐ No migration - keep both versions
   ```
3. Data transformation requirements: `___________________`
4. Rollback plan if issues arise: `___________________`

---

### Decision 16: Webhook Events

**Question**: What webhook events should be emitted?

Webhooks notify external systems when actions complete.

**Required webhook events** (check all that apply):
```
☐ Syllabus generation complete
☐ Lesson content generated
☐ Dialog generated
☐ Vocabulary generated
☐ Activity (drill) generated
☐ Image generated
☐ Audio generated
☐ Assessment completed
☐ Course planner task complete
☐ Custom event: ___________________
```

**Webhook payload requirements**:
```
☐ Standard payload (existing format)
☐ Extended payload (additional fields)
☐ Custom payload (specify in separate doc)
```

**New events to add to `WebhookEvent` enum**: `___________________`

---

### Decision 17: Error Handling & Fallbacks

**Question**: How should errors be handled?

**When AI generation fails**:
```
☐ Retry automatically (up to X times): ___
☐ Fall back to simpler prompt
☐ Use cached/template content
☐ Return error to user
☐ Queue for manual review
```

**When validation fails**:
```
☐ Attempt to fix automatically
☐ Regenerate with stricter constraints
☐ Return error with details
☐ Use partial results if available
```

**Timeout handling**:
```
Maximum wait time for generation: ___ seconds
Action on timeout: ___________________
```

**Monitoring & alerts**:
```
☐ Log all errors
☐ Alert on failure rate > ____%
☐ Alert on timeout rate > ____%
☐ Track generation quality metrics
```

---

### Decision 18: Development Timeline

**Question**: What is the implementation priority?

**Phase 1 - MVP** (must-have features):
```
1. ___________________
2. ___________________
3. ___________________
```

**Phase 2 - Enhancement** (should-have features):
```
1. ___________________
2. ___________________
3. ___________________
```

**Phase 3 - Future** (nice-to-have features):
```
1. ___________________
2. ___________________
3. ___________________
```

**Estimated implementation effort**:
```
☐ Small (1-2 days) - Minor variation of existing type
☐ Medium (3-5 days) - Some new components
☐ Large (1-2 weeks) - Significant new functionality
☐ Extra Large (2+ weeks) - Completely new paradigm
```

---

### Decision Summary Template

Use this template to document your decisions:

```markdown
# [USAGE_TYPE_NAME] - Implementation Decisions

**Date**: [Date]
**Decided By**: [Team/Person]
**Status**: ☐ Draft ☐ Under Review ☐ Approved ☐ Implemented

## Quick Reference
- **Usage Type Name**: ___________________
- **Behavioral Classification**: Option ___ (Unique/Variation/Hybrid/Evolution)
- **Similar To**: ___________________
- **Implementation Effort**: ___________________
- **MVP Target Date**: ___________________

## Key Decisions
[Copy relevant sections from decisions above]

## Open Questions
[List any unresolved issues]

## Risks & Mitigation
[Identify potential problems and solutions]

## Approval
- [ ] Product Owner
- [ ] Tech Lead
- [ ] AI Engineer
- [ ] QA Lead
```

---

## Step-by-Step Implementation Guide

**Prerequisites**: You should have completed all decisions in the previous section.

---

### Step 1: Add Usage Enum Value

**File**: `apps/ai/constants/enums.py`

**Action**: Add your new usage type to the `Usage` enum class.

**Location**: Around line 117 (inside the `Usage` class)

```python
class Usage(Enum):
    COURSE = "COURSE"
    LISTENING_PLACEMENT = "LISTENING_PLACEMENT"
    SPEAKING_PLACEMENT = "SPEAKING_PLACEMENT"
    READING_PLACEMENT = "READING_PLACEMENT"
    LESSON_EVALUATION = "LESSON_EVALUATION"
    LISTENING_LEARNING_EVALUATION = "LISTENING_LEARNING_EVALUATION"
    SPEAKING_LEARNING_EVALUATION = "SPEAKING_LEARNING_EVALUATION"
    READING_LEARNING_EVALUATION = "READING_LEARNING_EVALUATION"
    TEST_PREPARATION = "TEST_PREPARATION"
    SKILLS_COURSE = "SKILLS_COURSE"
    READING_COURSE = "READING_COURSE"
    LESSON_EVALUATION_READING = "LESSON_EVALUATION_READING"
    SHORTS_COURSE = "SHORTS_COURSE"
    YOUR_NEW_TYPE = "YOUR_NEW_TYPE"  # ← Add your new usage type here
```

**Naming Convention**:
- Use `UPPER_SNAKE_CASE`
- Be descriptive but concise
- Examples: `VIDEO_COURSE`, `GRAMMAR_INTENSIVE`, `BUSINESS_ENGLISH`

**Validation**:
```bash
# Test that enum is accessible
python manage.py shell
>>> from apps.ai.constants.enums import Usage
>>> Usage.YOUR_NEW_TYPE.value
'YOUR_NEW_TYPE'  # Should output your value
```

---

### Step 2: Update Course Usage Utilities

**File**: `apps/ai/utils/course_usage_utils.py`

**Importance**: ⭐⭐⭐⭐⭐ **CRITICAL** - This is the single most important step for maintaining consistency.

**Current Structure**:
```python
from apps.ai.constants.enums import Usage

def is_language_course(usage: str):
    return usage == Usage.COURSE.value or usage == Usage.READING_COURSE.value or usage == Usage.SHORTS_COURSE.value

def is_language_course_or_eval(usage: str):
    return usage == Usage.COURSE.value or usage == Usage.READING_COURSE.value or usage == Usage.LESSON_EVALUATION_READING.value or usage == Usage.LESSON_EVALUATION.value or usage == Usage.SHORTS_COURSE.value

def is_skills_course(usage: str):
    return usage == Usage.SKILLS_COURSE.value

def is_reading_course(usage: str):
    return usage == Usage.READING_COURSE.value

def is_conversation_course(usage: str):
    return usage == Usage.COURSE.value or usage == Usage.SHORTS_COURSE.value

def is_lesson_evaluation(usage: str):
    return usage == Usage.LESSON_EVALUATION.value or usage == Usage.LESSON_EVALUATION_READING.value

def is_conversation_course_or_eval(usage: str):
    return usage == Usage.COURSE.value or usage == Usage.LESSON_EVALUATION.value or usage == Usage.SHORTS_COURSE.value

def is_language_course_or_eval_or_placement(usage: str):
    return usage in (
        Usage.COURSE.value,
        Usage.READING_PLACEMENT.value,
        Usage.LISTENING_PLACEMENT.value,
        Usage.LESSON_EVALUATION.value,
        Usage.LESSON_EVALUATION_READING.value,
        Usage.SHORTS_COURSE.value,
    )

def is_skills_or_speaking_eval(usage: str):
    return usage == Usage.SKILLS_COURSE.value or usage == Usage.SPEAKING_LEARNING_EVALUATION.value
```

**Action**: Based on your Decision 3 (Grouping Strategy), do one or more of the following:

#### Option A: Create a New Standalone Utility Method

If your usage type has unique behavior:

```python
def is_your_new_type(usage: str):
    """Check if usage is YOUR_NEW_TYPE.
    
    Use this when: [Describe when to use this check]
    
    Args:
        usage: The usage string to check
        
    Returns:
        bool: True if usage is YOUR_NEW_TYPE
    """
    return usage == Usage.YOUR_NEW_TYPE.value
```

#### Option B: Add to Existing Utility Method

If your usage type shares behavior with existing types:

```python
def is_language_course(usage: str):
    """Check if usage is a language learning course.
    
    Includes: COURSE, READING_COURSE, SHORTS_COURSE, YOUR_NEW_TYPE
    """
    return (usage == Usage.COURSE.value or 
            usage == Usage.READING_COURSE.value or 
            usage == Usage.SHORTS_COURSE.value or
            usage == Usage.YOUR_NEW_TYPE.value)  # ← Add here
```

#### Option C: Create a Combination Method

If your usage type sometimes groups with others:

```python
def is_video_based_course(usage: str):
    """Check if usage type is video-based.
    
    Groups: VIDEO_COURSE, SHORTS_COURSE (because shorts use video)
    
    Use this when: Determining video player requirements
    """
    return usage == Usage.VIDEO_COURSE.value or usage == Usage.SHORTS_COURSE.value
```

**Best Practice**: Always include docstrings explaining:
1. What the method checks for
2. When to use it
3. What types are included

**Validation**:
```bash
python manage.py shell
>>> from apps.ai.utils.course_usage_utils import is_your_new_type
>>> is_your_new_type("YOUR_NEW_TYPE")
True
>>> is_your_new_type("COURSE")
False
```

---

### Step 3: Add Prompt Types (if needed)

**File**: `apps/ai/constants/enums.py`

**Action**: Add course-specific prompt types to the `PromptType` enum.

**Location**: Around line 56 (inside the `PromptType` class)

**When to add**: If your usage type needs custom prompts for any activities (based on Decision 4).

```python
class PromptType(Enum):
    # ... existing types ...
    
    # [YOUR_NEW_TYPE] - Add your usage type-specific prompt types
    YOUR_TYPE_MULTIPLE_CHOICES_READING = "your_type_multiple_choices_reading"
    YOUR_TYPE_MULTIPLE_CHOICES_DIALOG = "your_type_multiple_choices_dialog"
    YOUR_TYPE_FLASH_CARD_FACTS = "your_type_flash_card_facts"
    YOUR_TYPE_TRUE_FALSE_READING = "your_type_true_false_reading"
    YOUR_TYPE_TRUE_FALSE_DIALOG = "your_type_true_false_dialog"
    YOUR_TYPE_SPOKEN_EXPECTED_ANSWER = "your_type_spoken_expected_answer"
    YOUR_TYPE_SPEAKING_ANALYZER_SENTENCE = "your_type_speaking_analyzer"
    # Add others as needed based on supported activities
```

**Naming Convention**: `{USAGE_TYPE}_{ACTIVITY_TYPE}[_{CONTEXT}]`

**Examples**:
- `SKILLS_MULTIPLE_CHOICES_READING` - Skills course, multiple choice, reading context
- `READING_SPOKEN_EXPECTED_ANSWER` - Reading course, spoken answer drill
- `VIDEO_COMPREHENSION_QUIZ` - Video course, comprehension quiz activity

**Organization**: Group all prompt types for your usage type together and add a comment header.

**Validation**:
```bash
python manage.py shell
>>> from apps.ai.constants.enums import PromptType
>>> PromptType.YOUR_TYPE_MULTIPLE_CHOICES_READING.value
'your_type_multiple_choices_reading'
```

---

### Step 4: Create Course-Specific Prompt Utilities

**File**: `apps/ai/prompts/prompt_utils_[your_usage_type].py` (create new file)

**When to create**: If your usage type needs custom prompts (based on Decision 11).

**Action**: Create a new Python file with a class containing static methods for prompt generation.

**Reference existing files**:
- `prompt_utils_skills_drills.py` - For drill-based prompts
- `prompt_utils_skills_dialog.py` - For dialog prompts
- `prompt_utils_course_planner_reading.py` - For course planning prompts

**Template**:

```python
"""
Prompt utilities for [YOUR_USAGE_TYPE] course type.

This module contains prompt generation methods specific to [YOUR_USAGE_TYPE].
Use these prompts when generating content for [YOUR_USAGE_TYPE] courses.

Created: [Date]
Author: [Your Name]
"""

from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.utils.json_sample_utils import JsonSampleUtils
from apps.ai.prompts.prompt_utils_generic import PromptUtilsGeneric


class PromptUtils[YourUsageType]:
    """Prompt generation utilities for [YOUR_USAGE_TYPE] courses."""
    
    @staticmethod
    def prompt_generate_vocabulary(request_dto: RequestDataDto, line_count: int):
        """
        Generate vocabulary extraction prompt for [YOUR_USAGE_TYPE].
        
        Args:
            request_dto: Request data containing course and lesson info
            line_count: Number of vocabulary items to generate
            
        Returns:
            str: Complete prompt for AI model
        """
        course_data = request_dto.course_data
        lesson_data = request_dto.lesson_data
        
        # Extract key information
        target_language = course_data.get('target_language', 'English')
        instructional_language = course_data.get('instructional_language', 'English')
        level = course_data.get('level', '1')
        
        # Build the prompt
        prompt = f"""
You are an expert language instructor creating vocabulary for a {target_language} course.

Course Type: [YOUR_USAGE_TYPE]
Target Language: {target_language}
Instructional Language: {instructional_language}
Level: {level}

Task: Extract {line_count} key vocabulary words or phrases from the following content.

[Add your specific instructions here based on your usage type's needs]

Content:
{lesson_data.get('content', '')}

{PromptUtilsGeneric.return_json_no_wrap(JsonSampleUtils.vocabulary_sample())}
"""
        
        return prompt
    
    @staticmethod
    def prompt_generate_multiple_choice(request_dto: RequestDataDto):
        """
        Generate multiple choice question prompt for [YOUR_USAGE_TYPE].
        
        Args:
            request_dto: Request data containing vocabulary and course info
            
        Returns:
            str: Complete prompt for AI model
        """
        # Implementation here
        pass
    
    @staticmethod
    def prompt_generate_true_false(request_dto: RequestDataDto):
        """
        Generate true/false question prompt for [YOUR_USAGE_TYPE].
        
        Args:
            request_dto: Request data containing content and course info
            
        Returns:
            str: Complete prompt for AI model
        """
        # Implementation here
        pass
    
    # Add other prompt generation methods as needed based on Decision 4
    # (supported activities)
```

**Key Considerations**:

1. **Use existing utilities**: Import and use `PromptUtilsGeneric` for common patterns
2. **JSON formatting**: Use `JsonSampleUtils` to provide expected response formats
3. **Error handling**: Validate input data and provide clear error messages
4. **Documentation**: Add docstrings for every method
5. **Testing**: Test prompts with actual AI models to verify output quality

**Validation**:
```bash
python manage.py shell
>>> from apps.ai.prompts.prompt_utils_your_type import PromptUtilsYourType
>>> # Test that methods are accessible
>>> hasattr(PromptUtilsYourType, 'prompt_generate_vocabulary')
True
```

---

### Step 5: Update Generic Prompt Utilities

**File**: `apps/ai/prompts/prompt_utils_generic.py`

**Action**: Update the `generate_assistant_prompt()` method to handle your new usage type.

**Location**: Around line 110

**Current Structure**:
```python
@staticmethod
def generate_assistant_prompt(target_language: str, instructional_language: str, 
                              level: str, prompt: str, usage: Usage):
    if is_skills_course(usage):
        if level:
            return PromptUtilsGeneric.generate_skills_assistant_prompt_for_skills_course(level, prompt)
        else:
            return PromptUtilsGeneric.generate_assistant_prompt_without_level_for_skills_course(prompt)
    elif is_language_course_or_eval_or_placement(usage) or is_reading_course(usage):
        if level:
            return PromptUtilsGeneric.generate_assistant_prompt_with_level(target_language, instructional_language, level, prompt)
        else:
            return PromptUtilsGeneric.generate_assistant_prompt_without_level(target_language, instructional_language, prompt)
    else:
        raise Exception(f"Usage {usage} not supported")
```

**Action**: Add handling for your new usage type.

**Import first**:
```python
# At the top of the file (around line 1-5)
from apps.ai.utils.course_usage_utils import (
    is_skills_course, 
    is_language_course_or_eval_or_placement, 
    is_reading_course,
    is_your_new_type  # ← Add import
)
```

**Then update the method**:

```python
@staticmethod
def generate_assistant_prompt(target_language: str, instructional_language: str, 
                              level: str, prompt: str, usage: Usage):
    if is_skills_course(usage):
        # Skills course logic
        if level:
            return PromptUtilsGeneric.generate_skills_assistant_prompt_for_skills_course(level, prompt)
        else:
            return PromptUtilsGeneric.generate_assistant_prompt_without_level_for_skills_course(prompt)
    
    elif is_your_new_type(usage):  # ← Add your new type
        # Your new type logic
        if level:
            return PromptUtilsGeneric.generate_your_type_assistant_prompt_with_level(
                target_language, instructional_language, level, prompt)
        else:
            return PromptUtilsGeneric.generate_your_type_assistant_prompt_without_level(
                target_language, instructional_language, prompt)
    
    elif is_language_course_or_eval_or_placement(usage) or is_reading_course(usage):
        # Standard language course logic
        if level:
            return PromptUtilsGeneric.generate_assistant_prompt_with_level(target_language, instructional_language, level, prompt)
        else:
            return PromptUtilsGeneric.generate_assistant_prompt_without_level(target_language, instructional_language, prompt)
    
    else:
        raise Exception(f"Usage {usage} not supported")
```

**If needed, add helper methods**:

```python
@staticmethod
def generate_your_type_assistant_prompt_with_level(target_language: str, 
                                                   instructional_language: str,
                                                   level: str, 
                                                   prompt: str):
    """Generate assistant prompt for your usage type with level specification."""
    return f"""You are a {target_language} tutor specializing in [YOUR TYPE].
You are teaching at level {level}.
Instructions are provided in {instructional_language}.

[Add your specific instructions here]

{prompt}
"""

@staticmethod
def generate_your_type_assistant_prompt_without_level(target_language: str,
                                                      instructional_language: str,
                                                      prompt: str):
    """Generate assistant prompt for your usage type without level."""
    return f"""You are a {target_language} tutor specializing in [YOUR TYPE].
Instructions are provided in {instructional_language}.

[Add your specific instructions here]

{prompt}
"""
```

**Alternative**: If your usage type can reuse existing prompt generation, just add it to the appropriate elif condition:

```python
elif is_language_course_or_eval_or_placement(usage) or is_reading_course(usage) or is_your_new_type(usage):
    # Reuse existing logic
    ...
```

**Validation**:
```bash
python manage.py shell
>>> from apps.ai.prompts.prompt_utils_generic import PromptUtilsGeneric
>>> from apps.ai.constants.enums import Usage
>>> prompt = PromptUtilsGeneric.generate_assistant_prompt(
...     "Spanish", "English", "A1", "Test prompt", Usage.YOUR_NEW_TYPE.value
... )
>>> print(prompt)  # Should output your custom prompt
```

---

### Step 6: Update Syllabus Prompt Utilities

**File**: `apps/ai/prompts/prompt_utils_syllabus.py`

**Action**: Add a syllabus generation method for your new usage type (based on Decision 7).

**When to add**: If your usage type generates course syllabi.

**Current Structure**: The file contains methods like:
- `build_prompt_generate_syllabus()` - For standard courses
- `build_prompt_generate_reading_syllabus()` - For reading courses
- `build_prompt_generate_skill_syllabus()` - For skills courses

**Action**: Add a new method following the same pattern:

```python
@staticmethod
def build_prompt_generate_[your_type]_syllabus(
    prompt: str,
    lesson_count: int,
    target_language: str,
    instructional_language: str,
    level: str
) -> str:
    """
    Generate syllabus prompt for [YOUR_USAGE_TYPE] courses.
    
    Args:
        prompt: User's course description/requirements
        lesson_count: Number of lessons to generate
        target_language: Language being taught
        instructional_language: Language for instructions
        level: Proficiency level (e.g., A1, B2)
        
    Returns:
        str: Complete prompt for AI syllabus generation
    """
    
    # Add level-specific instructions if needed
    level_guidance = ""
    if level:
        level_guidance = f"""
This course is designed for {level} level students.
Adjust complexity and pacing accordingly.
"""
    
    # Build the complete prompt
    syllabus_prompt = f"""
You are an expert curriculum designer creating a {lesson_count}-lesson syllabus 
for a {target_language} {YOUR_USAGE_TYPE} course.

Target Language: {target_language}
Instructional Language: {instructional_language}
Level: {level}
Number of Lessons: {lesson_count}

{level_guidance}

Course Description:
{prompt}

Requirements for {YOUR_USAGE_TYPE} syllabus:
1. [Add specific requirement 1]
2. [Add specific requirement 2]
3. [Add specific requirement 3]
...

Create a comprehensive {lesson_count}-lesson syllabus that:
- [Specific goal 1]
- [Specific goal 2]
- [Specific goal 3]

{PromptUtilsGeneric.return_json_no_wrap(JsonSampleUtils.syllabus_sample())}

Important: Ensure each lesson builds upon previous lessons and follows 
the progression appropriate for {YOUR_USAGE_TYPE} courses.
"""
    
    return syllabus_prompt
```

**Customization Points**:

1. **Lesson Structure**: Define what each lesson should contain
2. **Progression Logic**: How should lessons build on each other?
3. **Assessment Integration**: How are assessments incorporated?
4. **Resource Requirements**: What materials are needed per lesson?

**Example Variations**:

```python
# For a video-based course
syllabus_prompt = f"""
...
Requirements for VIDEO_COURSE syllabus:
1. Each lesson should include 3-5 video segments (2-3 minutes each)
2. Include timestamps for key learning points
3. Suggest interactive elements (pause points, quizzes)
4. Provide video production notes (camera angles, b-roll suggestions)
...
"""

# For a skills-based course
syllabus_prompt = f"""
...
Requirements for SKILLS_COURSE syllabus:
1. Focus on practical application over theory
2. Include hands-on exercises for each skill
3. Define clear success criteria (what learners should be able to do)
4. Suggest real-world scenarios for practice
...
"""
```

**Validation**:
```bash
python manage.py shell
>>> from apps.ai.prompts.prompt_utils_syllabus import PromptUtilsSyllabus
>>> prompt = PromptUtilsSyllabus.build_prompt_generate_your_type_syllabus(
...     "Course about business communication",
...     10,
...     "English",
...     "Spanish",
...     "B1"
... )
>>> print(prompt[:200])  # Print first 200 chars to verify
```

---

### Step 7: Update Course Services

**File**: `apps/ai/services/course_services.py`

**Action**: Update the `generate_prompt_for_syllabus()` method to handle your new usage type.

**Location**: Around line 114

**Import first**:
```python
# At the top of the file (around line 1-15)
from apps.ai.utils.course_usage_utils import (
    is_conversation_course_or_eval, 
    is_reading_course, 
    is_skills_course,
    is_your_new_type  # ← Add import
)
```

**Current Structure**:
```python
def generate_prompt_for_syllabus(self, prompt: str, usage: str):
    if is_conversation_course_or_eval(usage):
        return PromptUtilsSyllabus.build_prompt_generate_syllabus(
            prompt, 
            self._lesson_count, 
            self.target_language, 
            self.instructional_language, 
            self.level)
    elif is_reading_course(usage):
        return PromptUtilsSyllabus.build_prompt_generate_reading_syllabus(
            prompt, 
            self._lesson_count, 
            self.target_language, 
            self.instructional_language, 
            self.level)
    elif is_skills_course(usage):
        return PromptUtilsSyllabus.build_prompt_generate_skill_syllabus(
            prompt, 
            self._lesson_count, 
            self.target_language, 
            self.instructional_language, 
            self.level)
    else:
        raise ValueError("Invalid usage")
```

**Action**: Add your new usage type:

```python
def generate_prompt_for_syllabus(self, prompt: str, usage: str):
    if is_conversation_course_or_eval(usage):
        return PromptUtilsSyllabus.build_prompt_generate_syllabus(
            prompt, 
            self._lesson_count, 
            self.target_language, 
            self.instructional_language, 
            self.level)
    elif is_reading_course(usage):
        return PromptUtilsSyllabus.build_prompt_generate_reading_syllabus(
            prompt, 
            self._lesson_count, 
            self.target_language, 
            self.instructional_language, 
            self.level)
    elif is_skills_course(usage):
        return PromptUtilsSyllabus.build_prompt_generate_skill_syllabus(
            prompt, 
            self._lesson_count, 
            self.target_language, 
            self.instructional_language, 
            self.level)
    elif is_your_new_type(usage):  # ← Add your new type
        return PromptUtilsSyllabus.build_prompt_generate_your_type_syllabus(
            prompt,
            self._lesson_count,
            self.target_language,
            self.instructional_language,
            self.level)
    else:
        raise ValueError(f"Invalid usage: {usage}")
```

**Best Practice**: Update the error message to include the usage value for better debugging.

**Validation**:
```bash
python manage.py shell
>>> from apps.ai.services.course_services import CourseServices
>>> # Create a test instance
>>> service = CourseServices(
...     assistant_data={},
...     target_language="English",
...     instructional_language="Spanish",
...     lesson_count=10,
...     level="B1",
...     usage="YOUR_NEW_TYPE"
... )
>>> prompt = service.generate_prompt_for_syllabus("Test course", "YOUR_NEW_TYPE")
>>> print(prompt[:200])  # Should output your custom syllabus prompt
```

---

### Step 8: Update Activity API Views

**File**: `apps/ai/api/views/activity_api_views.py`

**Importance**: ⭐⭐⭐⭐⭐ **CRITICAL** - This is where your usage type integrates with the API endpoints.

**Action**: For each activity generation endpoint, add logic to determine the correct prompt type for your usage.

**Import first**:
```python
# At the top of the file (around line 1-25)
from apps.ai.utils.course_usage_utils import (
    is_skills_course, 
    is_reading_course,
    is_your_new_type  # ← Add import
)
```

**Activity Endpoints to Update** (based on Decision 4 - Supported Activities):

#### 8a. Multiple Choice (Vocabulary) - Line ~101

```python
@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def generate_vocab_multiple_choice(request: requests.Request):
    request_dto = serialize_request(request, 'generate_vocab_multiple_choice', 
                                   WebhookEvent.MULTIPLE_CHOICES_AUGMENTED)
    usage = request_dto.course_data['usage']
    
    # Determine prompt type based on usage
    if is_skills_course(usage):
        prompt_type = PromptType.SKILLS_MULTIPLE_CHOICES_READING
    elif is_your_new_type(usage):  # ← Add your new type
        prompt_type = PromptType.YOUR_TYPE_MULTIPLE_CHOICES_READING
    else:
        prompt_type = PromptType.MULTIPLE_CHOICES_READING
    
    return handle_common_drill_request(
        request_dto=request_dto,
        drill_type=DrillType.MULTIPLE_CHOICES,
        prompt_type=prompt_type,
        debug_label='generate_vocab_multiple_choice'
    )
```

#### 8b. Multiple Choice (Dialog) - Line ~120

```python
@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def generate_dialog_multiple_choice(request: requests.Request):
    request_dto = serialize_request(request, 'generate_vocab_multiple_choice',
                                   WebhookEvent.MULTIPLE_CHOICES_AUGMENTED)
    usage = request_dto.course_data['usage']
    
    if is_skills_course(usage):
        prompt_type = PromptType.SKILLS_MULTIPLE_CHOICES_READING_DIALOG
    elif is_your_new_type(usage):  # ← Add your new type
        prompt_type = PromptType.YOUR_TYPE_MULTIPLE_CHOICES_DIALOG
    else:
        prompt_type = PromptType.MULTIPLE_CHOICES_READING_DIALOG
    
    return handle_common_drill_request(
        request_dto=request_dto,
        drill_type=DrillType.MULTIPLE_CHOICES,
        prompt_type=prompt_type,
        debug_label='generate_vocab_multiple_choice',
        handle_dialog=True
    )
```

#### 8c. Flash Cards - Line ~164

```python
@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def generate_syntax_flashcards(request: requests.Request):
    request_dto = serialize_request(request, 'generate_syntax_flashcards',
                                   WebhookEvent.MULTIPLE_CHOICES_AUGMENTED)
    usage = request_dto.course_data['usage']
    
    if is_skills_course(usage):
        prompt_type = PromptType.SKILLS_FLASH_CARD_FACTS
    elif is_your_new_type(usage):  # ← Add your new type
        prompt_type = PromptType.YOUR_TYPE_FLASH_CARD_FACTS
    else:
        prompt_type = PromptType.FLASH_CARD_SYNTAX
    
    lines = request_dto.ai_task_inputs['dialog_lines']
    if lines:
        random.shuffle(lines)
    
    return handle_common_drill_request(
        request_dto=request_dto,
        drill_type=DrillType.FLASH_CARD,
        prompt_type=prompt_type,
        debug_label='generate_syntax_flashcards',
        handle_dialog=True
    )
```

#### 8d. Spoken Answer - Line ~186

```python
@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def generate_spoken_answer(request: requests.Request):
    request_dto = serialize_request(request, 'generate_spoken_answer',
                                   WebhookEvent.SPOKEN_ANSWER_GENERATED)
    usage = request_dto.course_data['usage']
    
    if is_skills_course(usage):
        prompt_type = PromptType.SKILLS_SPOKEN_EXPECTED_ANSWER
    elif is_reading_course(usage):
        prompt_type = PromptType.READING_SPOKEN_EXPECTED_ANSWER
    elif is_your_new_type(usage):  # ← Add your new type
        prompt_type = PromptType.YOUR_TYPE_SPOKEN_EXPECTED_ANSWER
    else:
        prompt_type = PromptType.SPOKEN_ANSWER

    return handle_common_drill_request(
        request_dto=request_dto,
        drill_type=DrillType.SPOKEN_ANSWER,
        prompt_type=prompt_type,
        debug_label='generate_spoken_answer',
        handle_dialog=True
    )
```

#### 8e. Spoken Expected Answer - Line ~206

```python
@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def generate_spoken_expected_answer(request: requests.Request):
    request_dto = serialize_request(request, 'generate_spoken_expected_answer',
                                   WebhookEvent.SPOKEN_ANSWER_GENERATED)
    usage = request_dto.course_data['usage']
    
    if is_skills_course(usage):
        prompt_type = PromptType.SKILLS_SPOKEN_EXPECTED_ANSWER
    elif is_your_new_type(usage):  # ← Add your new type
        prompt_type = PromptType.YOUR_TYPE_SPOKEN_EXPECTED_ANSWER
    else:
        prompt_type = PromptType.SPOKEN_EXPECTED_ANSWER

    return handle_common_drill_request(
        request_dto=request_dto,
        drill_type=DrillType.SPOKEN_ANSWER,
        prompt_type=prompt_type,
        debug_label='generate_spoken_expected_answer',
        handle_dialog=True
    )
```

#### 8f. Speaking Analyzer - Line ~224

```python
@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def generate_speaking_analyzer(request: requests.Request):
    request_dto = serialize_request(request, 'generate-speaking_analyzer',
                                   WebhookEvent.SPEAKING_ANALYZER_GENERATED)
    usage = request_dto.course_data['usage']
    
    if is_skills_course(usage):
        prompt_type = PromptType.SKILLS_SPEAKING_ANALYZER_SENTENCE
    elif is_your_new_type(usage):  # ← Add your new type
        prompt_type = PromptType.YOUR_TYPE_SPEAKING_ANALYZER
    else:
        prompt_type = PromptType.SPEAKING_ANALYZER_SENTENCE 

    return handle_common_drill_request(
        request_dto=request_dto,
        drill_type=DrillType.SPEAKING_ANALYZER,
        prompt_type=prompt_type,
        debug_label='generate_speaking_analyzer',
        handle_dialog=True
    )
```

#### 8g. True/False (Reading) - Line ~243

```python
@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def generate_true_false(request: requests.Request):
    request_dto = serialize_request(request, 'generate_true_false',
                                   WebhookEvent.TRUE_FALSE_GENERATED)
    usage = request_dto.course_data['usage']
    
    if is_skills_course(usage):
        prompt_type = PromptType.SKILLS_TRUE_FALSE_READING
    elif is_your_new_type(usage):  # ← Add your new type
        prompt_type = PromptType.YOUR_TYPE_TRUE_FALSE_READING
    else:
        prompt_type = PromptType.TRUE_FALSE_READING
    
    return handle_common_drill_request(
        request_dto=request_dto,
        drill_type=DrillType.TRUE_FALSE,
        prompt_type=prompt_type,
        debug_label='generate_true_false',
        handle_dialog=True
    )
```

#### 8h. True/False (Dialog) - Line ~309

```python
@api_view(['POST'])
@authentication_classes([CustomBasicAuth])
def generate_true_false_dialog(request: requests.Request):
    request_dto = serialize_request(request, 'generate_dialog_true_false',
                                   WebhookEvent.TRUE_FALSE_GENERATED)
    usage = request_dto.course_data['usage']
    
    if is_skills_course(usage):
        prompt_type = PromptType.SKILLS_TRUE_FALSE_DIALOG
    elif is_your_new_type(usage):  # ← Add your new type
        prompt_type = PromptType.YOUR_TYPE_TRUE_FALSE_DIALOG
    else:
        prompt_type = PromptType.TRUE_FALSE_DIALOG

    return handle_common_drill_request(
        request_dto=request_dto,
        drill_type=DrillType.TRUE_FALSE,
        prompt_type=prompt_type,
        debug_label='generate_dialog_true_false',
        handle_dialog=True
    )
```

**Pattern to Follow**:

1. Get usage from `request_dto.course_data['usage']`
2. Use utility methods (e.g., `is_your_new_type(usage)`) to check usage type
3. Set appropriate `prompt_type` based on usage
4. Pass to `handle_common_drill_request()` with other parameters

**Note**: Only update endpoints for activities your usage type supports (Decision 4).

**Validation**:
```bash
# Test via API (requires running server)
curl -X POST http://localhost:8000/api/generate_vocab_multiple_choice \
  -H "Authorization: Basic [your-auth]" \
  -H "Content-Type: application/json" \
  -d '{
    "course_data": {"usage": "YOUR_NEW_TYPE", ...},
    ...
  }'
```

---

### Step 9: Update Dialog Services (if applicable)

**File**: `apps/ai/services/dialog_services.py`

**When to update**: If your usage type generates dialogs (based on Decision 5).

**Action**: Update the `generate_vocab_prompt()` method and potentially other dialog-related methods.

**Import first**:
```python
# At the top of the file (around line 6)
from apps.ai.utils.course_usage_utils import (
    is_conversation_course, 
    is_language_course_or_eval, 
    is_lesson_evaluation, 
    is_skills_or_speaking_eval,
    is_your_new_type  # ← Add import
)
```

**Also import your prompt utility if created**:
```python
from apps.ai.prompts.prompt_utils_your_type import PromptUtilsYourType  # If created
```

**Location**: Around line 123

**Current Structure**:
```python
def generate_vocab_prompt(self, request_dto: RequestDataDto):
    if is_language_course_or_eval(request_dto.course_data['usage']):
        return PromptUtilsDialog.prompt_generate_vocabulary_with_extant_lines(request_dto, 1)
    elif is_skills_or_speaking_eval(request_dto.course_data['usage']):
        return PromptUtilsSkillsDialog.prompt_generate_vocabulary_with_extant_lines(request_dto, 1)
    else:
        raise Exception('generate_vocab_prompt usage not found')
```

**Action**: Add your new usage type:

```python
def generate_vocab_prompt(self, request_dto: RequestDataDto):
    usage = request_dto.course_data['usage']
    
    if is_language_course_or_eval(usage):
        return PromptUtilsDialog.prompt_generate_vocabulary_with_extant_lines(request_dto, 1)
    elif is_skills_or_speaking_eval(usage):
        return PromptUtilsSkillsDialog.prompt_generate_vocabulary_with_extant_lines(request_dto, 1)
    elif is_your_new_type(usage):  # ← Add your new type
        return PromptUtilsYourType.prompt_generate_vocabulary_with_extant_lines(request_dto, 1)
    else:
        raise Exception(f'generate_vocab_prompt usage not found: {usage}')
```

**Alternative**: If your usage type can reuse existing dialog prompts:

```python
def generate_vocab_prompt(self, request_dto: RequestDataDto):
    usage = request_dto.course_data['usage']
    
    # If your type uses same logic as language courses
    if is_language_course_or_eval(usage) or is_your_new_type(usage):
        return PromptUtilsDialog.prompt_generate_vocabulary_with_extant_lines(request_dto, 1)
    elif is_skills_or_speaking_eval(usage):
        return PromptUtilsSkillsDialog.prompt_generate_vocabulary_with_extant_lines(request_dto, 1)
    else:
        raise Exception(f'generate_vocab_prompt usage not found: {usage}')
```

**Other methods that may need updates**:

- `generate_dialog_prompt()` - If dialog structure differs
- `post_process_dialog()` - If dialog processing differs
- `validate_dialog()` - If validation rules differ

**Validation**:
```bash
python manage.py shell
>>> from apps.ai.services.dialog_services import DialogServices
>>> from apps.ai.api.dtos.request_data_dto import RequestDataDto
>>> # Create test request_dto with your usage type
>>> # Test that appropriate prompt is returned
```

---

### Step 10: Update Vocabulary Services (if needed)

**File**: `apps/ai/services/vocabulary_services.py`

**When to update**: If vocabulary extraction/generation differs for your usage type (based on Decision 6).

**Review the file first**:
```bash
grep -n "usage" apps/ai/services/vocabulary_services.py
```

**Common methods that may need updates**:

- `_build_prompt_for_vocabulary()` - Vocabulary extraction prompts
- `process_vocabulary()` - Post-processing of extracted vocabulary
- `validate_vocabulary()` - Validation rules

**Example Update**:

```python
def _build_prompt_for_vocabulary(self, request_dto: RequestDataDto):
    """Build vocabulary extraction prompt based on usage type."""
    usage = request_dto.course_data['usage']
    
    if is_conversation_course(usage):
        # Standard conversation vocabulary
        return self._build_conversation_vocab_prompt(request_dto)
    elif is_your_new_type(usage):
        # Custom vocabulary extraction for your type
        return self._build_your_type_vocab_prompt(request_dto)
    else:
        # Default/fallback
        return self._build_default_vocab_prompt(request_dto)
```

**Note**: Many usage types can share vocabulary logic. Only create custom handling if truly needed.

---

### Step 11: Update Course Planner Services (if applicable)

**When to update**: If your usage type needs course planning features (based on Decision 9).

**Files to potentially update**:

#### 11a. Course Planner Service

**File**: `apps/ai/services/course_planner_service.py`

This service already imports and uses course usage utilities. Review and add your type to relevant conditionals:

```python
# The file already imports utilities
from apps.ai.utils.course_usage_utils import (
    is_conversation_course, 
    is_language_course, 
    is_reading_course, 
    is_skills_course,
    is_your_new_type  # ← Add import if needed
)
```

**Review methods**:
- `generate_course_plan()` - Main planning method
- `generate_lesson_content()` - Lesson generation
- `validate_course_structure()` - Validation logic

**Add handling where appropriate**:
```python
if is_conversation_course(usage):
    # Conversation course planning
    ...
elif is_reading_course(usage):
    # Reading course planning
    ...
elif is_skills_course(usage):
    # Skills course planning
    ...
elif is_your_new_type(usage):
    # Your type planning
    ...
```

#### 11b. Course Planner Dialog Services

**File**: `apps/ai/services/course_planner_dialog_services.py`

Update if your usage type generates dialogs as part of course planning.

#### 11c. Course Planner PDF Services

**File**: `apps/ai/services/course_planner_pdf_services.py`

Update if your usage type exports PDFs with custom formatting.

**Example**:
```python
def generate_pdf_layout(self, usage: str):
    """Determine PDF layout based on usage type."""
    if is_conversation_course(usage):
        return self._conversation_layout()
    elif is_reading_course(usage):
        return self._reading_layout()
    elif is_your_new_type(usage):
        return self._your_type_layout()  # Custom layout
    else:
        return self._default_layout()
```

---

### Step 12: Create Dedicated Service Layer (optional)

**When to create**: If your usage type has significant unique business logic that doesn't fit into existing services.

**Example**: `apps/ai/services/shorts_activity_services.py` was created for SHORTS_COURSE.

**File**: `apps/ai/services/[your_type]_services.py`

**Template**:

```python
"""
Service layer for [YOUR_USAGE_TYPE] course type.

This module handles business logic specific to [YOUR_USAGE_TYPE] courses,
including content generation, validation, and processing.

Created: [Date]
Author: [Your Name]
"""

import logging
from typing import Dict, List, Optional

from apps.ai.api.dtos.request_data_dto import RequestDataDto
from apps.ai.constants.enums import Usage, PromptType
from apps.ai.utils.course_usage_utils import is_your_new_type


class YourTypeServices:
    """Business logic for [YOUR_USAGE_TYPE] courses."""
    
    logger = logging.getLogger('ai')
    
    def __init__(self):
        """Initialize [YOUR_USAGE_TYPE] services."""
        pass
    
    def generate_content(self, request_dto: RequestDataDto) -> Dict:
        """
        Generate content for [YOUR_USAGE_TYPE] course.
        
        Args:
            request_dto: Request data containing course and lesson info
            
        Returns:
            Dict: Generated content
            
        Raises:
            ValueError: If request data is invalid
        """
        # Validate usage type
        usage = request_dto.course_data.get('usage')
        if not is_your_new_type(usage):
            raise ValueError(f"Invalid usage type for this service: {usage}")
        
        # Your business logic here
        self.logger.info(f"Generating content for {usage}")
        
        # Implementation...
        
        return {}
    
    def validate_content(self, content: Dict, request_dto: RequestDataDto) -> bool:
        """
        Validate generated content for [YOUR_USAGE_TYPE].
        
        Args:
            content: Generated content to validate
            request_dto: Original request data
            
        Returns:
            bool: True if valid, False otherwise
        """
        # Your validation logic here
        return True
    
    def process_response(self, ai_response: str, request_dto: RequestDataDto) -> Dict:
        """
        Process AI response for [YOUR_USAGE_TYPE].
        
        Args:
            ai_response: Raw response from AI model
            request_dto: Original request data
            
        Returns:
            Dict: Processed and structured response
        """
        # Your processing logic here
        return {}
```

**When to use dedicated services**:

✅ **Create dedicated service if**:
- Complex multi-step processing needed
- Unique validation rules
- Specialized data transformations
- Integration with external systems
- Significant code reuse across endpoints

❌ **Don't create if**:
- Logic is simple (< 50 lines)
- Can be handled in existing services
- No unique processing required

---

### Step 13: Update Webhook Events (if needed)

**File**: `apps/ai/constants/enums.py`

**When to update**: If your usage type needs custom webhook events (based on Decision 16).

**Location**: Around line 4 (inside the `WebhookEvent` enum)

**Current Structure**:
```python
class WebhookEvent(Enum):
    ASSISTANT_ID = 'assistant.info'
    DIALOG_GENERATED = 'course.dialog_generated'
    DIALOG_IMAGE_GENERATED = 'course.dialog_image_generated'
    # ... many more events ...
```

**Action**: Add new events if needed:

```python
class WebhookEvent(Enum):
    # ... existing events ...
    
    # [YOUR_USAGE_TYPE] events
    YOUR_TYPE_CONTENT_GENERATED = 'course.your_type_content_generated'
    YOUR_TYPE_LESSON_COMPLETED = 'course.your_type_lesson_completed'
    YOUR_TYPE_ASSESSMENT_GRADED = 'course.your_type_assessment_graded'
    # Add other events as needed
```

**Then update webhook sending code** where appropriate:

**File**: Various service files that generate content

**Example**:
```python
# After successful generation
WebhookServices.send_data_to_webhook(
    request_dto=response,
    label='your_type_content_generated',
    webhook_event=WebhookEvent.YOUR_TYPE_CONTENT_GENERATED
)
```

**Common webhook integration points**:
- End of content generation
- After validation passes
- When assessment is completed
- When course is published

---

## Testing Your New Usage Type

**Critical**: Testing should happen incrementally as you implement, not all at the end.

---

### Test 1: Enum and Utility Methods

**What to test**: Basic setup is correct.

```bash
python manage.py shell
```

```python
# Test enum
from apps.ai.constants.enums import Usage
assert hasattr(Usage, 'YOUR_NEW_TYPE')
print(f"✓ Usage enum added: {Usage.YOUR_NEW_TYPE.value}")

# Test utility methods
from apps.ai.utils.course_usage_utils import is_your_new_type
assert is_your_new_type("YOUR_NEW_TYPE") == True
assert is_your_new_type("COURSE") == False
print("✓ Utility method works correctly")

# Test prompt types
from apps.ai.constants.enums import PromptType
assert hasattr(PromptType, 'YOUR_TYPE_MULTIPLE_CHOICES_READING')
print("✓ Prompt types added")
```

---

### Test 2: Prompt Generation

**What to test**: Prompts are generated correctly.

```python
from apps.ai.prompts.prompt_utils_generic import PromptUtilsGeneric
from apps.ai.constants.enums import Usage

# Test assistant prompt
prompt = PromptUtilsGeneric.generate_assistant_prompt(
    target_language="Spanish",
    instructional_language="English",
    level="A1",
    prompt="Test prompt",
    usage=Usage.YOUR_NEW_TYPE.value
)

assert prompt is not None
assert "Spanish" in prompt
print("✓ Assistant prompt generated")
print(f"Preview: {prompt[:200]}...")

# Test syllabus prompt
from apps.ai.prompts.prompt_utils_syllabus import PromptUtilsSyllabus

syllabus_prompt = PromptUtilsSyllabus.build_prompt_generate_your_type_syllabus(
    prompt="Business communication course",
    lesson_count=10,
    target_language="English",
    instructional_language="Spanish",
    level="B1"
)

assert syllabus_prompt is not None
assert "10" in syllabus_prompt  # lesson count
print("✓ Syllabus prompt generated")
```

---

### Test 3: Course Services

**What to test**: Syllabus generation works end-to-end.

```python
from apps.ai.services.course_services import CourseServices

# Create service instance
service = CourseServices(
    assistant_data={},
    target_language="English",
    instructional_language="Spanish",
    lesson_count=10,
    level="B1",
    usage="YOUR_NEW_TYPE"
)

# Test prompt generation
prompt = service.generate_prompt_for_syllabus(
    "Create a course about business communication",
    "YOUR_NEW_TYPE"
)

assert prompt is not None
print("✓ Course service generates prompts correctly")
```

---

### Test 4: Activity API Endpoints

**What to test**: API endpoints route to correct prompt types.

**Setup**: Create test data in `test/test-gen-output/subdomain.json` (in backend repo).

**Method 1: Unit Test**

Create `tests/test_your_usage_type.py`:

```python
import pytest
from django.test import RequestFactory
from apps.ai.api.views.activity_api_views import generate_vocab_multiple_choice
from apps.ai.constants.enums import Usage

@pytest.fixture
def request_factory():
    return RequestFactory()

def test_vocab_multiple_choice_your_type(request_factory):
    """Test that YOUR_TYPE routes to correct prompt type."""
    
    # Create mock request
    request = request_factory.post('/api/generate_vocab_multiple_choice', {
        'course_data': {
            'usage': 'YOUR_NEW_TYPE',
            'target_language': 'English',
            # ... other required fields
        },
        # ... other required data
    })
    
    # Call endpoint (may need to mock authentication)
    response = generate_vocab_multiple_choice(request)
    
    # Verify response
    assert response.status_code == 200
    # Add more assertions as needed
```

**Method 2: Integration Test via API**

```bash
# Start the server
python manage.py runserver

# In another terminal, test the endpoint
curl -X POST http://localhost:8000/api/generate_vocab_multiple_choice \
  -H "Authorization: Basic $(echo -n 'username:password' | base64)" \
  -H "Content-Type: application/json" \
  -d '{
    "course_data": {
      "usage": "YOUR_NEW_TYPE",
      "target_language": "Spanish",
      "instructional_language": "English",
      "level": "A1",
      "course_id": "test-course-123"
    },
    "lesson_data": {
      "lesson_id": "test-lesson-456",
      "content": "Test content for vocabulary extraction"
    },
    "ai_task_inputs": {
      "vocabulary": [
        {"word": "hola", "translation": "hello"},
        {"word": "adiós", "translation": "goodbye"}
      ]
    }
  }'
```

---

### Test 5: Dialog Generation (if applicable)

**What to test**: Dialogs are generated with correct structure.

```python
from apps.ai.services.dialog_services import DialogServices
from apps.ai.api.dtos.request_data_dto import RequestDataDto

# Create test request
request_dto = RequestDataDto(
    course_data={
        'usage': 'YOUR_NEW_TYPE',
        'target_language': 'Spanish',
        'instructional_language': 'English',
        'level': 'A1'
    },
    lesson_data={
        'lesson_id': 'test-lesson',
        'prompt': 'Create a dialog about ordering food'
    },
    ai_task_inputs={}
)

# Test dialog generation
dialog_service = DialogServices()
result = dialog_service.generate_dialog(request_dto)

assert result is not None
assert 'lines' in result  # or whatever your dialog structure uses
print("✓ Dialog generated successfully")
```

---

### Test 6: End-to-End Course Creation

**What to test**: Complete course creation flow.

**Manual Test Steps**:

1. **Create a course** with your new usage type (via admin or API)
2. **Generate syllabus** - Verify structure and content
3. **Generate lesson content** - Verify lessons are created correctly
4. **Generate activities** - Test each supported activity type:
   - Multiple choice
   - Flash cards
   - True/false
   - Spoken answer
   - etc.
5. **Check webhooks** - Verify events are fired
6. **Review generated content** - Quality check

**Automated E2E Test**:

```python
# tests/test_e2e_your_usage_type.py

def test_complete_course_creation():
    """Test complete course creation flow for YOUR_TYPE."""
    
    # 1. Create course
    course_data = {
        'usage': 'YOUR_NEW_TYPE',
        'target_language': 'Spanish',
        'instructional_language': 'English',
        'level': 'B1',
        'lesson_count': 5
    }
    
    course_service = CourseServices(**course_data)
    
    # 2. Generate syllabus
    syllabus = course_service.generate_syllabus("Business communication course")
    assert syllabus is not None
    assert len(syllabus['lessons']) == 5
    
    # 3. Generate lesson content for each lesson
    for lesson in syllabus['lessons']:
        content = generate_lesson_content(lesson)
        assert content is not None
        
        # 4. Generate activities
        activities = generate_activities(content, 'YOUR_NEW_TYPE')
        assert len(activities) > 0
    
    print("✓ E2E test passed")
```

---

### Test 7: Performance Testing

**What to test**: Generation times are acceptable (based on Decision 14).

```python
import time
from apps.ai.services.course_services import CourseServices

def test_generation_performance():
    """Test that generation completes within acceptable time."""
    
    service = CourseServices(
        assistant_data={},
        target_language="English",
        instructional_language="Spanish",
        lesson_count=10,
        level="B1",
        usage="YOUR_NEW_TYPE"
    )
    
    # Test syllabus generation time
    start = time.time()
    prompt = service.generate_prompt_for_syllabus("Test course", "YOUR_NEW_TYPE")
    elapsed = time.time() - start
    
    assert elapsed < 1.0  # Should be very fast (just prompt generation)
    print(f"✓ Prompt generation: {elapsed:.2f}s")
    
    # Test actual AI generation time (requires API call)
    start = time.time()
    # result = service.call_ai_to_generate_syllabus(prompt)
    # elapsed = time.time() - start
    # assert elapsed < 60.0  # Should complete within 1 minute
    # print(f"✓ AI generation: {elapsed:.2f}s")
```

---

### Test 8: Error Handling

**What to test**: Errors are handled gracefully.

```python
def test_invalid_usage_handling():
    """Test that invalid usage types are rejected."""
    
    from apps.ai.services.course_services import CourseServices
    
    try:
        service = CourseServices(
            assistant_data={},
            target_language="English",
            instructional_language="Spanish",
            lesson_count=10,
            level="B1",
            usage="INVALID_USAGE_TYPE"
        )
        
        prompt = service.generate_prompt_for_syllabus("Test", "INVALID_USAGE_TYPE")
        assert False, "Should have raised ValueError"
    except ValueError as e:
        assert "Invalid usage" in str(e)
        print("✓ Invalid usage properly rejected")

def test_missing_required_fields():
    """Test handling of missing required fields."""
    
    # Test with missing level
    # Test with missing target_language
    # etc.
    pass
```

---

### Test Checklist

Use this checklist to track testing progress:

**Unit Tests**:
- [ ] Enum values are accessible
- [ ] Utility methods return correct boolean values
- [ ] Prompt types are defined
- [ ] Prompt generation methods exist and return strings
- [ ] Service methods handle your usage type
- [ ] Error cases raise appropriate exceptions

**Integration Tests**:
- [ ] API endpoints route to correct prompt types
- [ ] Course services generate correct prompts
- [ ] Dialog services (if applicable) work correctly
- [ ] Vocabulary services (if applicable) work correctly
- [ ] Course planner services (if applicable) work correctly
- [ ] Webhooks fire at appropriate times

**End-to-End Tests**:
- [ ] Complete course creation works
- [ ] Syllabus generation produces valid structure
- [ ] Lesson content generation works
- [ ] All supported activities can be generated:
  - [ ] Multiple choice (vocabulary)
  - [ ] Multiple choice (dialog)
  - [ ] Flash cards
  - [ ] True/false (reading)
  - [ ] True/false (dialog)
  - [ ] Spoken answer
  - [ ] Speaking analyzer
  - [ ] [Other activities you support]
- [ ] Generated content meets quality standards
- [ ] Performance meets requirements (Decision 14)

**Regression Tests**:
- [ ] Existing usage types still work
- [ ] No breaking changes to shared code
- [ ] Backward compatibility maintained (if applicable)

---

## Common Patterns & Best Practices

### Pattern 1: Behavioral Grouping

**Problem**: Multiple usage types share similar behavior.

**Solution**: Group them in utility methods rather than repeating checks everywhere.

**Good**:
```python
# In course_usage_utils.py
def is_video_based_course(usage: str):
    """Check if course uses video content."""
    return usage in (Usage.VIDEO_COURSE.value, Usage.SHORTS_COURSE.value)

# In services/views
if is_video_based_course(usage):
    # Shared video logic
    ...
```

**Bad**:
```python
# Repeated in multiple places
if usage == Usage.VIDEO_COURSE.value or usage == Usage.SHORTS_COURSE.value:
    ...
```

**When to group**:
- ✅ Types share 80%+ of logic
- ✅ Behavior conceptually belongs together
- ✅ Future types might join the group

**When NOT to group**:
- ❌ Only superficially similar
- ❌ Different edge cases or exceptions
- ❌ Likely to diverge in future

---

### Pattern 2: Cascading Conditionals

**Problem**: Need to check usage type in priority order.

**Solution**: Order conditionals from most specific to most general.

**Good**:
```python
if is_video_course_premium(usage):
    # Most specific - premium video features
    ...
elif is_video_course(usage):
    # More specific - all video courses
    ...
elif is_language_course(usage):
    # More general - all language courses
    ...
else:
    # Default/fallback
    ...
```

**Bad**:
```python
if is_language_course(usage):
    # Too broad - catches video courses first!
    ...
elif is_video_course(usage):
    # Never reached if video courses are also language courses
    ...
```

**Order**:
1. Most specific/specialized types
2. Moderate specificity
3. Broad categories
4. Defaults/fallbacks

---

### Pattern 3: Prompt Type Naming

**Problem**: Inconsistent naming makes code hard to understand.

**Solution**: Follow established naming convention strictly.

**Convention**: `{USAGE_TYPE}_{ACTIVITY_TYPE}[_{CONTEXT}]`

**Examples**:
- ✅ `SKILLS_MULTIPLE_CHOICES_READING` - Clear structure
- ✅ `VIDEO_COMPREHENSION_QUIZ` - Descriptive
- ✅ `BUSINESS_VOCABULARY_EXTRACTION` - Domain + activity
- ❌ `MC_SKILLS` - Too abbreviated
- ❌ `MULTIPLE_CHOICE_FOR_SKILLS_COURSE` - Too verbose
- ❌ `skills_multiple_choice` - Wrong case

**Components**:
1. **USAGE_TYPE**: Your usage type name (e.g., VIDEO, SKILLS, BUSINESS)
2. **ACTIVITY_TYPE**: The drill/activity (e.g., MULTIPLE_CHOICES, FLASH_CARD, TRUE_FALSE)
3. **CONTEXT** (optional): Additional context (e.g., READING, DIALOG, LISTENING)

---

### Pattern 4: Import Organization

**Problem**: Messy imports make code hard to read and maintain.

**Solution**: Follow consistent import organization.

**Standard Order**:
```python
# 1. Python standard library
import os
import json
from typing import Dict, List, Optional

# 2. Third-party packages
from django.http import JsonResponse
from rest_framework.decorators import api_view

# 3. Local enums and constants
from apps.ai.constants.enums import Usage, PromptType, WebhookEvent

# 4. Local utilities (ALWAYS import course_usage_utils)
from apps.ai.utils.course_usage_utils import (
    is_skills_course,
    is_reading_course,
    is_your_new_type
)
from apps.ai.utils.debug_utils import DebugUtils

# 5. Local DTOs
from apps.ai.api.dtos.request_data_dto import RequestDataDto

# 6. Local services
from apps.ai.services.vocabulary_services import VocabularyServices

# 7. Local prompts
from apps.ai.prompts.prompt_utils_generic import PromptUtilsGeneric
```

**Tips**:
- Use blank lines to separate groups
- Alphabetize within groups (optional but helpful)
- Use parentheses for multi-line imports
- Group related imports together

---

### Pattern 5: Error Messages

**Problem**: Generic error messages make debugging difficult.

**Solution**: Include context in error messages.

**Good**:
```python
if not is_your_new_type(usage):
    raise ValueError(
        f"Invalid usage type '{usage}' for YourTypeServices. "
        f"Expected 'YOUR_NEW_TYPE'. "
        f"Please check course configuration."
    )
```

**Better**:
```python
raise ValueError(
    f"Invalid usage type for this operation.\n"
    f"  Received: {usage}\n"
    f"  Expected: YOUR_NEW_TYPE\n"
    f"  Course ID: {course_data.get('course_id', 'unknown')}\n"
    f"  Lesson ID: {lesson_data.get('lesson_id', 'unknown')}"
)
```

**Include**:
- What was received
- What was expected
- Where the error occurred (course/lesson IDs)
- Actionable guidance (if possible)

---

### Pattern 6: Docstring Standards

**Problem**: Undocumented functions are hard to use and maintain.

**Solution**: Add comprehensive docstrings.

**Template**:
```python
def your_function(usage: str, level: str) -> Dict:
    """
    [One-line summary of what function does]
    
    [Optional: More detailed explanation if needed, including:
     - When to use this function
     - How it relates to other functions
     - Important caveats or limitations]
    
    Args:
        usage: The course usage type (e.g., 'COURSE', 'YOUR_NEW_TYPE')
        level: Proficiency level (e.g., 'A1', 'B2', 'C1')
        
    Returns:
        Dict containing:
            - key1 (str): Description of key1
            - key2 (List[str]): Description of key2
            
    Raises:
        ValueError: If usage type is not supported
        KeyError: If required fields are missing
        
    Example:
        >>> result = your_function('YOUR_NEW_TYPE', 'B1')
        >>> print(result['key1'])
        'expected value'
    """
    pass
```

**Required for**:
- All public methods
- All utility functions
- Any non-obvious logic

---

### Pattern 7: Configuration Over Code

**Problem**: Hardcoding values makes changes difficult.

**Solution**: Use configuration files or constants where appropriate.

**Consider**:
```python
# Instead of hardcoding in multiple places:
if level == "A1":
    min_words = 5
elif level == "A2":
    min_words = 8
# ... etc

# Use a configuration dictionary:
LEVEL_CONFIG = {
    'A1': {'min_words': 5, 'max_complexity': 2},
    'A2': {'min_words': 8, 'max_complexity': 3},
    'B1': {'min_words': 12, 'max_complexity': 4},
    # ... etc
}

min_words = LEVEL_CONFIG[level]['min_words']
```

**Benefits**:
- Easier to modify
- More maintainable
- Self-documenting
- Consistent across codebase

---

### Pattern 8: Fail Fast

**Problem**: Errors occur deep in processing, making debugging hard.

**Solution**: Validate inputs early and fail fast with clear messages.

**Good**:
```python
def generate_content(self, request_dto: RequestDataDto) -> Dict:
    """Generate content."""
    
    # Validate immediately at function entry
    usage = request_dto.course_data.get('usage')
    if not usage:
        raise ValueError("Missing required field: usage")
    
    if not is_your_new_type(usage):
        raise ValueError(f"Invalid usage type: {usage}")
    
    level = request_dto.course_data.get('level')
    if not level:
        raise ValueError("Missing required field: level")
    
    # Now proceed with confidence
    return self._do_generation(request_dto)
```

**Bad**:
```python
def generate_content(self, request_dto: RequestDataDto) -> Dict:
    # No validation - will fail mysteriously later
    result = self._do_generation(request_dto)
    return result
```

---

### Pattern 9: Service Method Signatures — The Exemplar Pattern

**Problem**: When extending activity services (like `conversation_activity_services.py`), developers often call vocabulary and dialog handler methods with wrong signatures, parameter order, or missing required arguments. This is the #1 source of runtime errors.

**Solution**: When calling `VocabularyServices` or `PostDialogUtils` methods, **copy the exact call from the exemplar, then modify only what needs changing.**

**Critical Methods and Their Correct Signatures**:

#### `VocabularyServices.handle_drills_for_vocabulary()`
```python
# ✅ CORRECT - Named parameters, all required args
self.vocabulary_services.handle_drills_for_vocabulary(
    vocabularies=args.vocab_chunk.data,           # ← List of vocabulary objects
    request_dto=PostDialogUtils.create_request_dto_instance(
        args.request_dto, args.lesson_position, args.lesson_flow_group
    ),
    drill_type=DrillType.MATCHING,                 # ← Enum, not string
    prompt_type=PromptType.MATCHING,               # ← REQUIRED: controls prompt generation
    item_count=2                                    # ← REQUIRED: number of items
)

# ❌ WRONG - Missing prompt_type and item_count
self.vocabulary_services.handle_drills_for_vocabulary(
    vocab_chunk, request_dto, dialog_dto, DrillType.MATCHING, 
    lesson_position, lesson_flow_group
)

# ❌ WRONG - Using .value on enum (breaks the enum pattern)
self.vocabulary_services.handle_drills_for_vocabulary(
    vocabularies=args.vocab_chunk.data,
    request_dto=request_dto,
    drill_type=DrillType.MATCHING.value,          # ← DON'T USE .value
    prompt_type=PromptType.MATCHING,
    item_count=2
)
```

#### `VocabularyServices.handle_drills_for_dialog()`
```python
# ✅ CORRECT - Named parameters, lines required, no dialog_dto
self.vocabulary_services.handle_drills_for_dialog(
    lines=matching_lines,                          # ← List of DialogLineDto objects
    request_dto=PostDialogUtils.create_request_dto_instance(
        args.request_dto, args.lesson_position, args.lesson_flow_group
    ),
    drill_type=DrillType.SPEAKING_ANALYZER,
    prompt_type=PromptType.SPEAKING_ANALYZER_SENTENCE,
    item_count=1
)

# ❌ WRONG - Missing lines parameter, has dialog_dto (not needed)
self.vocabulary_services.handle_drills_for_dialog(
    request_dto, dialog_dto, DrillType.SPOKEN_ANSWER, 
    lesson_position, lesson_flow_group
)

# ❌ WRONG - Wrong order, missing prompt_type
self.vocabulary_services.handle_drills_for_dialog(
    dialog_dto.lines, request_dto, DrillType.SPEAKING_ANALYZER.value,
    1, 1000
)
```

#### `VocabularyServices.handle_drills_for_combining_vocabulary_and_dialog()`
```python
# ✅ CORRECT - Vocabularies AND lines (both required)
self.vocabulary_services.handle_drills_for_combining_vocabulary_and_dialog(
    vocabularies=args.vocab_chunk.data,            # ← Vocabulary list
    lines=matching_lines,                          # ← Dialog line list
    request_dto=PostDialogUtils.create_request_dto_instance(
        args.request_dto, args.lesson_position, args.lesson_flow_group
    ),
    drill_type=DrillType.LISTENING_MULTIPLE_CHOICES,
    prompt_type=PromptType.MULTIPLE_CHOICES_LISTENING_VOCABULARY,
    item_count=3
)

# ❌ WRONG - Missing vocabularies parameter
self.vocabulary_services.handle_drills_for_combining_vocabulary_and_dialog(
    args.vocab_chunk.data, request_dto, dialog_dto, 
    DrillType.LISTENING_MULTIPLE_CHOICES, lesson_position, lesson_flow_group
)
```

#### `PostDialogUtils.generate_lesson_inputs_response()`
```python
# ✅ CORRECT - With vocab_chunk and webhook_url
PostDialogUtils.generate_lesson_inputs_response(
    PostDialogUtils.create_request_dto_instance(
        request_dto, lesson_position, lesson_flow_group
    ),
    lesson_position,
    lesson_flow_group,
    vocab_chunk,                                   # ← Required for context
    self.webhook_url                               # ← Your service's webhook_url
)

# ❌ WRONG - Missing vocab_chunk and webhook_url
PostDialogUtils.generate_lesson_inputs_response(
    request_dto, dialog_dto, lesson_position, lesson_flow_group
)

# ❌ WRONG - Wrong order
PostDialogUtils.generate_lesson_inputs_response(
    request_dto, lesson_position, lesson_flow_group  # Missing last 2 args
)
```

#### `PostDialogUtils.handle_syntax_drill()`
```python
# ✅ CORRECT - Lines first, then all required args
PostDialogUtils.handle_syntax_drill(
    matching_lines,                                # ← List of dialog lines
    args.request_dto,
    PromptType.FLASH_CARD_SYNTAX_INVERSE,
    args.lesson_position,
    args.lesson_flow_group,
    self.vocabulary_services,                     # ← Service instance
    item_count=4                                   # ← Optional but common
)

# ❌ WRONG - Wrong arg order, missing service
PostDialogUtils.handle_syntax_drill(
    args.dialog_dto.lines, args.request_dto, 
    PromptType.FLASH_CARD_SYNTAX, 
    args.lesson_position, args.lesson_flow_group
)
```

**How to Get This Right**:

1. **Find the exemplar service** (e.g., `conversation_activity_services.py` for conversation courses)
2. **Copy a method call exactly** from the exemplar
3. **Verify parameter names**: Use named parameters, not positional
4. **Use enums, not strings**: `DrillType.MATCHING`, not `DrillType.MATCHING.value`
5. **Check required parameters**: Look at where `prompt_type` and `item_count` appear in the exemplar
6. **Run tests immediately** after making changes — runtime signature mismatches will fail
7. **If unsure about a method signature, read the method definition** in `vocabulary_services.py` or `post_dialog_utils.py` — parameter order matters

**Why This Matters**:
- Python doesn't enforce parameter order if you use named arguments (correct)
- But if you mix positional and named, or use wrong names, the error occurs **at runtime**, often deep in processing
- AI-generated code frequently gets this wrong because it "reads" the pattern but doesn't verify signatures

---

## File Reference Quick Guide

This section provides a quick reference of all files you'll likely need to modify.

### Core Files (Always Modify)

| File | Purpose | Typical Changes | Priority |
|------|---------|-----------------|----------|
| `apps/ai/constants/enums.py` | Define enums | Add Usage and PromptType values | ⭐⭐⭐⭐⭐ |
| `apps/ai/utils/course_usage_utils.py` | Centralize usage checks | Add utility methods | ⭐⭐⭐⭐⭐ |
| `apps/ai/prompts/prompt_utils_generic.py` | Generic prompts | Add usage type handling | ⭐⭐⭐⭐ |
| `apps/ai/services/course_services.py` | Course operations | Add syllabus generation | ⭐⭐⭐⭐ |

### Prompt Files (Usually Modify)

| File | Purpose | Typical Changes | Priority |
|------|---------|-----------------|----------|
| `apps/ai/prompts/prompt_utils_syllabus.py` | Syllabus prompts | Add syllabus generation method | ⭐⭐⭐⭐ |
| `apps/ai/prompts/prompt_utils_[your_type].py` | Custom prompts | Create new file for custom prompts | ⭐⭐⭐ |

### Activity Files (Usually Modify)

| File | Purpose | Typical Changes | Priority |
|------|---------|-----------------|----------|
| `apps/ai/api/views/activity_api_views.py` | Activity endpoints | Add usage checks to each endpoint | ⭐⭐⭐⭐⭐ |

### Service Files (Conditionally Modify)

| File | Purpose | When to Modify | Priority |
|------|---------|----------------|----------|
| `apps/ai/services/dialog_services.py` | Dialog generation | If your type generates dialogs | ⭐⭐⭐ |
| `apps/ai/services/vocabulary_services.py` | Vocabulary extraction | If vocabulary handling differs | ⭐⭐ |
| `apps/ai/services/course_planner_service.py` | Course planning | If integrating with planner | ⭐⭐ |
| `apps/ai/services/course_planner_dialog_services.py` | Planner dialogs | If planner generates dialogs | ⭐⭐ |
| `apps/ai/services/course_planner_pdf_services.py` | PDF export | If custom PDF layout needed | ⭐ |
| `apps/ai/services/[your_type]_services.py` | Custom logic | If significant unique logic | ⭐⭐ |

### Support Files (Rarely Modify)

| File | Purpose | When to Modify |
|------|---------|----------------|
| `apps/ai/utils/json_sample_utils.py` | JSON samples | If new response structures |
| `apps/ai/api/dtos/request_data_dto.py` | Request DTOs | If new request fields |
| `apps/ai/services/webhook_services.py` | Webhooks | If custom webhook logic |
| `apps/ai/utils/debug_utils.py` | Debugging | If custom debug output |

### Test Files (Always Create)

| File | Purpose | What to Test |
|------|---------|--------------|
| `tests/test_[your_type].py` | Unit tests | Utility methods, prompt generation |
| `tests/test_e2e_[your_type].py` | Integration tests | End-to-end course creation |
| `tests/test_api_[your_type].py` | API tests | Endpoint routing and responses |

---

## Examples from Existing Usage Types

Learn from how existing usage types are implemented.

---

### Example 1: SKILLS_COURSE (Completely Unique)

**Characteristics**:
- **Unique behavior**: Very different from language courses
- **Own utilities**: `is_skills_course()` standalone method
- **Own prompts**: Dedicated `prompt_utils_skills_*` files
- **Own services**: Specialized processing logic
- **All activities customized**: Every activity has SKILLS_* prompt type

**Files Created/Modified**:
```
✓ apps/ai/constants/enums.py - Added SKILLS_COURSE and SKILLS_* prompt types
✓ apps/ai/utils/course_usage_utils.py - Added is_skills_course()
✓ apps/ai/prompts/prompt_utils_skills_drills.py - NEW FILE for drill prompts
✓ apps/ai/prompts/prompt_utils_skills_dialog.py - NEW FILE for dialog prompts
✓ apps/ai/prompts/prompt_utils_generic.py - Added SKILLS_COURSE handling
✓ apps/ai/prompts/prompt_utils_syllabus.py - Added skills syllabus method
✓ apps/ai/services/course_services.py - Added skills syllabus routing
✓ apps/ai/api/views/activity_api_views.py - Added skills checks to all activities
✓ apps/ai/services/dialog_services.py - Added skills dialog handling
```

**Implementation Pattern**:
```python
# All checks use standalone utility
if is_skills_course(usage):
    # Skills-specific logic
    prompt_type = PromptType.SKILLS_MULTIPLE_CHOICES_READING
    prompt = PromptUtilsSkillsDrills.generate_prompt(...)
else:
    # Other types
    ...
```

**When to follow this pattern**:
- ✅ Your type has fundamentally different pedagogy
- ✅ Different content structure
- ✅ Different assessment methods
- ✅ Will have many courses/high importance

---

### Example 2: SHORTS_COURSE (Mostly Shared)

**Characteristics**:
- **Shared behavior**: Very similar to COURSE, just shorter
- **Grouped utilities**: Included in `is_conversation_course()` and `is_language_course()`
- **Shared prompts**: Uses same prompts as COURSE in most places
- **Dedicated service**: `shorts_activity_services.py` for unique processing
- **Few custom activities**: Most activities reuse COURSE prompts

**Files Created/Modified**:
```
✓ apps/ai/constants/enums.py - Added SHORTS_COURSE
✓ apps/ai/utils/course_usage_utils.py - Added to existing utility methods
✓ apps/ai/services/shorts_activity_services.py - NEW FILE for unique logic
✓ apps/ai/prompts/prompt_utils_syllabus.py - Reuses conversation syllabus
✓ apps/ai/services/course_services.py - Grouped with COURSE
✓ apps/ai/api/views/activity_api_views.py - Mostly reuses COURSE prompts
```

**Implementation Pattern**:
```python
# Grouped with similar types
if is_conversation_course(usage):  # Includes SHORTS_COURSE
    # Shared logic for both COURSE and SHORTS_COURSE
    prompt_type = PromptType.MULTIPLE_CHOICES_READING
    ...

# Unique handling only where needed
if usage == Usage.SHORTS_COURSE.value:
    # Shorts-specific logic (e.g., shorter content)
    max_length = 50  # Shorter than regular courses
```

**When to follow this pattern**:
- ✅ Your type is a variation of existing type
- ✅ 80%+ logic can be reused
- ✅ Differences are mostly in scale/quantity, not quality
- ✅ Lower strategic importance

---

### Example 3: READING_COURSE (Mixed)

**Characteristics**:
- **Mixed behavior**: Some unique, some shared
- **Standalone + grouped**: Has `is_reading_course()` but also in `is_language_course()`
- **Some custom prompts**: Reading-specific syllabus and some activities
- **Selective customization**: Only customizes where reading focus matters
- **Strategic grouping**: Part of language courses for most operations

**Files Created/Modified**:
```
✓ apps/ai/constants/enums.py - Added READING_COURSE and READING_* prompt types
✓ apps/ai/utils/course_usage_utils.py - Added is_reading_course() + included in groups
✓ apps/ai/prompts/prompt_utils_syllabus.py - Added reading syllabus method
✓ apps/ai/prompts/prompt_utils_generic.py - Grouped with language courses
✓ apps/ai/services/course_services.py - Has own syllabus generation
✓ apps/ai/api/views/activity_api_views.py - Custom prompt for spoken answer only
```

**Implementation Pattern**:
```python
# Most operations group with language courses
if is_language_course(usage):  # Includes READING_COURSE
    # Shared language course logic
    ...

# Specific operations use standalone check
if is_reading_course(usage):
    # Reading-specific logic
    prompt_type = PromptType.READING_SPOKEN_EXPECTED_ANSWER
    ...
```

**When to follow this pattern**:
- ✅ Your type shares core behavior but needs customization in specific areas
- ✅ Most operations can be grouped, some need special handling
- ✅ Want flexibility to diverge in future
- ✅ Moderate strategic importance

---

### Comparison Table

| Aspect | SKILLS_COURSE | SHORTS_COURSE | READING_COURSE |
|--------|---------------|---------------|----------------|
| **Uniqueness** | Completely different | Minor variation | Selective differences |
| **Utility Strategy** | Standalone only | Grouped only | Standalone + grouped |
| **Prompt Files** | Multiple new files | Reuse existing | One new + reuse |
| **Service Files** | Multiple custom | One custom | Reuse existing |
| **Activity Customization** | All activities | Few activities | Select activities |
| **Code Volume** | ~2000 lines | ~500 lines | ~800 lines |
| **Implementation Time** | 2 weeks | 3 days | 1 week |
| **Maintenance Effort** | High | Low | Medium |

---

## Troubleshooting

Common issues and how to resolve them.

---

### Issue: "Invalid usage" Error

**Symptoms**:
```
ValueError: Invalid usage: YOUR_NEW_TYPE
```

**Cause**: Forgot to add handling in a service/view method.

**Solution**:
1. Note which file/method raised the error (check stack trace)
2. Open that file
3. Find the usage type checks
4. Add your usage type to the appropriate condition

**Example Fix**:
```python
# Before (causes error)
if is_skills_course(usage):
    ...
elif is_language_course(usage):
    ...
else:
    raise ValueError(f"Invalid usage: {usage}")  # ← Error here

# After (fixed)
if is_skills_course(usage):
    ...
elif is_language_course(usage):
    ...
elif is_your_new_type(usage):  # ← Add this
    ...
else:
    raise ValueError(f"Invalid usage: {usage}")
```

**Prevention**: Search for "Invalid usage" or "not supported" across the codebase and proactively add handling.

---

### Issue: Wrong Prompt Being Used

**Symptoms**:
- Generated content doesn't match expectations
- Activities are generic instead of customized
- AI responses don't follow your usage type's requirements

**Cause**: Conditional logic ordering issue - a broader check is catching your type before the specific check.

**Solution**: Reorder conditionals from most specific to most general.

**Example Fix**:
```python
# Before (wrong order)
if is_language_course(usage):  # ← Too broad, catches everything
    prompt_type = PromptType.MULTIPLE_CHOICES_READING
elif is_your_new_type(usage):  # ← Never reached!
    prompt_type = PromptType.YOUR_TYPE_MULTIPLE_CHOICES
    
# After (correct order)
if is_your_new_type(usage):  # ← Most specific first
    prompt_type = PromptType.YOUR_TYPE_MULTIPLE_CHOICES
elif is_language_course(usage):  # ← Broader check second
    prompt_type = PromptType.MULTIPLE_CHOICES_READING
```

**Prevention**: Always structure conditionals as specific → general → default.

---

### Issue: Import Errors

**Symptoms**:
```
ImportError: cannot import name 'is_your_new_type' from 'apps.ai.utils.course_usage_utils'
ModuleNotFoundError: No module named 'apps.ai.prompts.prompt_utils_your_type'
```

**Cause**: Forgot to:
1. Create the file
2. Define the function/class
3. Add the import statement

**Solution**:
1. Verify the file exists: `ls -la apps/ai/utils/course_usage_utils.py`
2. Verify the function is defined: `grep "def is_your_new_type" apps/ai/utils/course_usage_utils.py`
3. Verify the import is correct: Check spelling, path, and function name match exactly

**Example Fix**:
```python
# Wrong import (causes error)
from apps.ai.utils.course_usage_utils import is_yournewtype  # ← Wrong name

# Correct import
from apps.ai.utils.course_usage_utils import is_your_new_type  # ← Matches function name exactly
```

**Prevention**: Use IDE auto-complete for imports to avoid typos.

---

### Issue: Webhook Not Firing

**Symptoms**:
- External system not receiving notifications
- Logs show content generated but no webhook event
- Integration broken

**Cause**: Didn't add webhook event or didn't call webhook service.

**Solution**:

**Step 1**: Verify event is defined in enum:
```python
# apps/ai/constants/enums.py
class WebhookEvent(Enum):
    # ... existing events ...
    YOUR_TYPE_CONTENT_GENERATED = 'course.your_type_content_generated'  # ← Must exist
```

**Step 2**: Verify webhook is called after generation:
```python
# In your service/view after successful generation
from apps.ai.services.webhook_services import WebhookServices
from apps.ai.constants.enums import WebhookEvent

# After content generation succeeds
WebhookServices.send_data_to_webhook(
    request_dto=response,
    label='your_type_content_generated',
    webhook_event=WebhookEvent.YOUR_TYPE_CONTENT_GENERATED  # ← Must be called
)
```

**Step 3**: Check webhook configuration:
```python
# Verify webhook URL is configured
# Check logs for webhook delivery errors
# Test with webhook.site or similar service
```

**Prevention**: Add webhook calls immediately after implementing generation logic.

---

### Issue: AttributeError on Usage Enum

**Symptoms**:
```
AttributeError: type object 'Usage' has no attribute 'YOUR_NEW_TYPE'
```

**Cause**: Enum value not added or incorrect access pattern.

**Solution**:

**Check 1**: Verify enum is defined:
```python
# apps/ai/constants/enums.py
class Usage(Enum):
    # ... existing values ...
    YOUR_NEW_TYPE = "YOUR_NEW_TYPE"  # ← Must exist
```

**Check 2**: Access correctly:
```python
# Wrong - trying to access as attribute of class
if usage == Usage.YOUR_NEW_TYPE:  # ← Error if not using .value
    ...

# Correct - compare with .value
if usage == Usage.YOUR_NEW_TYPE.value:  # ← Correct
    ...

# Or use utility method (recommended)
if is_your_new_type(usage):  # ← Best
    ...
```

**Prevention**: Always use utility methods instead of direct enum access.

---

### Issue: Prompt Returns Generic Content

**Symptoms**:
- AI generates content that doesn't match your usage type's style
- Content is too generic or not specialized enough
- Quality is lower than expected

**Cause**: Prompt doesn't provide enough context or constraints.

**Solution**: Enhance your prompt with:

1. **Explicit instructions**:
```python
prompt = f"""
You are creating content for a {YOUR_TYPE} course.

IMPORTANT: {YOUR_TYPE} courses have these characteristics:
1. [Specific characteristic 1]
2. [Specific characteristic 2]
3. [Specific characteristic 3]

Follow these requirements strictly:
- [Requirement 1]
- [Requirement 2]
...
```

2. **Examples** (few-shot prompting):
```python
prompt += """

EXAMPLES of good {YOUR_TYPE} content:

Example 1:
[Provide example]

Example 2:
[Provide example]

Now create content following these examples:
"""
```

3. **Constraints**:
```python
prompt += f"""

CONSTRAINTS:
- Maximum length: {max_length} words
- Complexity level: {level}
- Must include: {required_elements}
- Must avoid: {forbidden_elements}
"""
```

**Prevention**: Test prompts with AI model during development, iterate until quality is acceptable.

---

### Issue: Generated JSON Doesn't Match Expected Format

**Symptoms**:
```
JSONDecodeError: Expecting property name enclosed in double quotes
KeyError: 'expected_field'
ValidationError: Invalid response structure
```

**Cause**: AI model returned different format than expected.

**Solution**:

**Step 1**: Use `JsonSampleUtils` to provide clear format:
```python
from apps.ai.utils.json_sample_utils import JsonSampleUtils

prompt += f"""
{PromptUtilsGeneric.return_json_no_wrap(JsonSampleUtils.vocabulary_sample())}
"""
```

**Step 2**: Add explicit schema to prompt:
```python
prompt += """
Return EXACTLY this structure:
{
  "items": [
    {
      "field1": "string value",
      "field2": 123,
      "field3": ["array", "values"]
    }
  ],
  "metadata": {
    "total": 0
  }
}

Do NOT add extra fields.
Do NOT wrap in another object.
Do NOT include explanatory text outside the JSON.
"""
```

**Step 3**: Add response validation:
```python
def validate_response(response_json: dict) -> bool:
    """Validate AI response has expected structure."""
    required_fields = ['items', 'metadata']
    
    for field in required_fields:
        if field not in response_json:
            raise ValueError(f"Missing required field: {field}")
    
    return True
```

**Prevention**: Always provide JSON schema in prompts, validate responses immediately.

---

### Issue: Tests Passing but API Returns Errors

**Symptoms**:
- Unit tests pass
- Integration tests pass
- API returns 400/500 errors

**Cause**: Test environment differs from API environment (auth, data format, etc.).

**Solution**:

**Step 1**: Test via actual API:
```bash
# Use curl or Postman to test endpoint
curl -X POST http://localhost:8000/api/endpoint \
  -H "Authorization: Basic ..." \
  -H "Content-Type: application/json" \
  -d @test_payload.json
```

**Step 2**: Check authentication:
```python
# Verify auth is configured correctly
@authentication_classes([CustomBasicAuth])  # ← Present on endpoint?
```

**Step 3**: Validate request format:
```python
# Check serializer is handling new fields
# Verify all required fields are present
# Check field types match expectations
```

**Step 4**: Add API integration test:
```python
# tests/test_api_your_type.py
def test_api_endpoint_with_auth():
    """Test endpoint with actual authentication."""
    client = APIClient()
    client.credentials(HTTP_AUTHORIZATION='Basic ' + b64encode('user:pass'))
    
    response = client.post('/api/endpoint', {
        'course_data': {'usage': 'YOUR_NEW_TYPE', ...},
        ...
    })
    
    assert response.status_code == 200
```

**Prevention**: Include API-level tests in test suite, not just unit tests.

---

### Issue: Memory/Performance Problems

**Symptoms**:
- Requests timing out
- Server running out of memory
- Slow response times

**Cause**: Generating too much content or processing inefficiently.

**Solution**:

**Step 1**: Add limits:
```python
# Limit content generation
MAX_LESSONS = 50  # Don't allow 1000-lesson courses
MAX_ACTIVITIES_PER_LESSON = 20
MAX_VOCABULARY_ITEMS = 100

if lesson_count > MAX_LESSONS:
    raise ValueError(f"Too many lessons requested: {lesson_count}. Max: {MAX_LESSONS}")
```

**Step 2**: Process in batches:
```python
# Instead of generating all at once
for lesson in lessons:
    generate_lesson_content(lesson)  # ← Sequential, one at a time
```

**Step 3**: Add timeouts:
```python
import signal

def timeout_handler(signum, frame):
    raise TimeoutError("Generation took too long")

signal.signal(signal.SIGALRM, timeout_handler)
signal.alarm(60)  # 60 second timeout
try:
    result = generate_content()
finally:
    signal.alarm(0)  # Cancel alarm
```

**Step 4**: Add caching:
```python
from django.core.cache import cache

def get_or_generate(cache_key, generator_func):
    """Get from cache or generate and cache."""
    result = cache.get(cache_key)
    if result is None:
        result = generator_func()
        cache.set(cache_key, result, timeout=3600)  # Cache for 1 hour
    return result
```

**Prevention**: Set resource limits from the start, monitor performance in staging.

---

## Validation Checklist

Use this comprehensive checklist before considering your implementation complete.

### Core Implementation

- [ ] **Step 1**: Added `YOUR_NEW_TYPE` to `Usage` enum in `enums.py`
- [ ] **Step 2**: Created utility method(s) in `course_usage_utils.py`
  - [ ] Standalone method created (if needed)
  - [ ] Added to existing grouped methods (if applicable)
  - [ ] Docstrings added explaining when to use
- [ ] **Step 3**: Added prompt types to `PromptType` enum (if needed)
  - [ ] Followed naming convention: `{USAGE}_{ACTIVITY}[_{CONTEXT}]`
  - [ ] All supported activities have prompt types
- [ ] **Step 4**: Created custom prompt utility file (if needed)
  - [ ] File created: `prompt_utils_[your_type].py`
  - [ ] Class created: `PromptUtils[YourType]`
  - [ ] Methods for all supported activities
  - [ ] Docstrings added to all methods
- [ ] **Step 5**: Updated `prompt_utils_generic.py`
  - [ ] Imported utility method
  - [ ] Added handling in `generate_assistant_prompt()`
  - [ ] Created helper methods (if needed)
- [ ] **Step 6**: Updated `prompt_utils_syllabus.py`
  - [ ] Added syllabus generation method
  - [ ] Method follows existing patterns
  - [ ] Docstring added
- [ ] **Step 7**: Updated `course_services.py`
  - [ ] Imported utility method
  - [ ] Added handling in `generate_prompt_for_syllabus()`
- [ ] **Step 8**: Updated `activity_api_views.py`
  - [ ] Imported utility methods
  - [ ] Updated all relevant activity endpoints:
    - [ ] `generate_vocab_multiple_choice()`
    - [ ] `generate_dialog_multiple_choice()`
    - [ ] `generate_syntax_flashcards()`
    - [ ] `generate_spoken_answer()`
    - [ ] `generate_spoken_expected_answer()`
    - [ ] `generate_speaking_analyzer()`
    - [ ] `generate_true_false()`
    - [ ] `generate_true_false_dialog()`

### Conditional Implementation

- [ ] **Step 9**: Updated `dialog_services.py` (if applicable)
  - [ ] Imported utility method
  - [ ] Imported custom prompt utility (if created)
  - [ ] Updated `generate_vocab_prompt()`
  - [ ] Updated other dialog methods (if needed)
- [ ] **Step 10**: Updated `vocabulary_services.py` (if needed)
  - [ ] Custom vocabulary extraction logic added
  - [ ] Validation rules updated
- [ ] **Step 11**: Updated course planner services (if applicable)
  - [ ] `course_planner_service.py` updated
  - [ ] `course_planner_dialog_services.py` updated (if applicable)
  - [ ] `course_planner_pdf_services.py` updated (if applicable)
- [ ] **Step 12**: Created dedicated service file (if needed)
  - [ ] File created: `[your_type]_services.py`
  - [ ] Business logic implemented
  - [ ] Validation methods added
- [ ] **Step 13**: Updated webhook events (if needed)
  - [ ] Added events to `WebhookEvent` enum
  - [ ] Webhook calls added after generation
  - [ ] Webhook configuration tested

### Testing

- [ ] **Unit Tests**
  - [ ] Enum values are accessible
  - [ ] Utility methods return correct values
  - [ ] Prompt generation works
  - [ ] Service methods handle usage type
  - [ ] Error cases handled properly
- [ ] **Integration Tests**
  - [ ] API endpoints route correctly
  - [ ] Course services work end-to-end
  - [ ] Dialog services work (if applicable)
  - [ ] Webhooks fire correctly
- [ ] **End-to-End Tests**
  - [ ] Complete course creation works
  - [ ] Syllabus generation produces valid output
  - [ ] Lesson content generation works
  - [ ] All activities can be generated
  - [ ] Generated content meets quality standards
- [ ] **Performance Tests**
  - [ ] Generation completes within time limits
  - [ ] No memory issues
  - [ ] Handles expected load

### Quality Assurance

- [ ] **Code Quality**
  - [ ] All code follows existing patterns
  - [ ] Imports organized correctly
  - [ ] Docstrings added to all public methods
  - [ ] Error messages are descriptive
  - [ ] No hardcoded values (use constants)
- [ ] **Documentation**
  - [ ] Decision document completed
  - [ ] Code comments added where needed
  - [ ] Examples provided for complex logic
  - [ ] README updated (if applicable)
- [ ] **Backward Compatibility**
  - [ ] Existing usage types still work
  - [ ] No breaking changes to shared code
  - [ ] Migration plan created (if needed)

### Deployment Readiness

- [ ] **Configuration**
  - [ ] Environment variables set (if needed)
  - [ ] Feature flags configured (if using)
  - [ ] Database migrations ready (if needed)
- [ ] **Monitoring**
  - [ ] Logging added for key operations
  - [ ] Error tracking configured
  - [ ] Performance metrics defined
  - [ ] Alerts configured
- [ ] **Rollout Plan**
  - [ ] Staging deployment successful
  - [ ] Production deployment plan documented
  - [ ] Rollback plan documented
  - [ ] Communication plan for users/stakeholders

---

## Frontend Integration Requirements

When you add a new usage type to the Django AI service, you **must also update the frontend** so users can:
- Create courses of the new type
- See the new type in course libraries
- Access course planner features (if supported)
- Display activities correctly during lesson flow

### Frontend Changes Required

The following changes are required in the `immersio-frontend-nextjs` repository:

#### 1. Add Enum Value

**File:** `src/common/enums.ts`

Add your new type to the `UsageCourse` enum:

```typescript
export enum UsageCourse {
  Course = 'COURSE',
  ReadingCourse = 'READING_COURSE',
  SkillsCourse = 'SKILLS_COURSE',
  YourNewType = 'YOUR_NEW_TYPE',  // Add here
  // ... other types
}
```

**Important**: The enum key must match the backend enum value. Use `UPPER_SNAKE_CASE` for the value.

#### 2. Update Screen Selection Logic

**File:** `src/helper/usage-screen-selection-helper.ts`

Add cases in two critical functions:

- `lessonFlowActivityScreenSelect()` - Maps drill types to lesson flow screens
- `lessonFlowEndOfSessionScreenSelect()` - Determines the completion screen

```typescript
case UsageCourse.YourNewType:
  switch (drillType) {
    case DrillType.MultipleChoices:
      return LessonFlowScreenSelector.LessonFlowMultipleChoice;
    // ... other drill types
    default:
      return LessonFlowScreenSelector.UnknownCase;
  }
```

#### 3. Update UI Behavior Helpers

**File:** `src/helper/usage-course-and-drilltype-helper.ts`

Review and update all classification functions:
- `isCourse()` - Is it a full course?
- `isTest()` - Is it a test/assessment?
- `isPlacement()` - Is it a placement test?
- `isEvaluation()` - Is it an evaluation?
- `getUsageTranslationKey()` - Translation key mapping
- `getLearningFocusOptionsByUsageCourse()` - Available learning focus options
- Other UI behavior functions as needed

```typescript
export function isCourse(usage: UsageCourse): boolean {
  return (
    usage === UsageCourse.Course ||
    usage === UsageCourse.SkillsCourse ||
    usage === UsageCourse.ReadingCourse ||
    usage === UsageCourse.YourNewType ||  // Add if applicable
    // ... other types
  );
}
```

#### 4. Add Icon Representation

**File:** `src/components/atoms/UsageCourseIcon.tsx`

Add an icon case for your new type:

```typescript
case UsageCourse.YourNewType:
  return <YourIcon {...iconProps} />;
```

#### 5. Add Translations

**File:** `src/locales/en.json`

Add display name and description under the `course_creator` section:

```json
{
  "course_creator": {
    "your_new_type": "Your New Type Display Name",
    "your_new_type_description": "A compelling description that explains the purpose and benefits of this course type."
  }
}
```

#### 6. Update Course Creation Forms

**Files:**
- `src/components/organisms/CourseCreator/CourseGenerationForm.tsx`
- `src/components/organisms/CourseCreator/CourseInfoForm.tsx`
- `src/components/molecules/CoursePlannerForm/CoursePlannerWelcomeStep.tsx`

Add your type to the course type selection logic.

#### 7. Activity-Specific Components (If Needed)

**Files:** `src/components/organisms/DrillMagic/*`

If your usage type requires different behavior in activity components, add conditional logic:

```typescript
if (usage === UsageCourse.YourNewType) {
  // Custom behavior for your type
}
```

### Frontend Implementation Checklist

- [ ] Enum value added to `UsageCourse` in `src/common/enums.ts`
- [ ] Screen selection logic updated in `usage-screen-selection-helper.ts`
- [ ] Helper functions updated in `usage-course-and-drilltype-helper.ts`
- [ ] Icon added to `UsageCourseIcon.tsx`
- [ ] Translation keys added to all locale files
- [ ] Course creation forms updated
- [ ] Activity components updated (if needed)
- [ ] Course library display tested
- [ ] Lesson flow navigation tested
- [ ] All drill types render correctly

### Synchronization Between Frontend and Backend

**Critical**: The usage type value **must match exactly** between:
- Backend: `apps/ai/constants/enums.py` → `Usage` enum
- Frontend: `src/common/enums.ts` → `UsageCourse` enum

**Example**:
- Backend: `YOUR_NEW_TYPE = 'YOUR_NEW_TYPE'`
- Frontend: `YourNewType = 'YOUR_NEW_TYPE'`

❌ **DON'T DO THIS** (mismatched values):
```typescript
// Frontend enum has different value than backend
YourNewType = 'DIFFERENT_VALUE'  // ❌ Will cause API validation errors
```

✅ **DO THIS** (matching values):
```typescript
// Backend
YOUR_NEW_TYPE = 'YOUR_NEW_TYPE'

// Frontend
YourNewType = 'YOUR_NEW_TYPE'  // ✅ Values match
```

### Testing Frontend Changes

- [ ] Create course with new type succeeds
- [ ] Course appears in library with correct icon/label
- [ ] Lesson creation works
- [ ] Activity creation works for all supported drill types
- [ ] Lesson flow navigation works correctly
- [ ] End-of-session screen displays properly
- [ ] Translations display correctly in all supported languages

---

## Additional Resources

### Internal Documentation

- **Existing usage type implementations**: Review files for `SKILLS_COURSE`, `READING_COURSE`, `SHORTS_COURSE`
- **Test data**: `test/test-gen-output/subdomain.json` (in backend repo)
- **API documentation**: (Add link if available)
- **Architecture overview**: `STRUCTURE.md` in repo root

### Key Classes and Utilities

**DTOs (Data Transfer Objects)**:
- `apps/ai/api/dtos/request_data_dto.py` - Request structure
- `apps/ai/api/dtos/dialog_dto.py` - Dialog structure
- `apps/ai/api/dtos/vocabulary_dto.py` - Vocabulary structure

**Utilities**:
- `apps/ai/utils/json_sample_utils.py` - JSON response samples
- `apps/ai/utils/debug_utils.py` - Debugging helpers
- `apps/ai/utils/exception_utils.py` - Error handling
- `utils/json_utils.py` - JSON processing

**Services**:
- `apps/ai/services/webhook_services.py` - Webhook integration
- `apps/ai/services/ai_job_response_services.py` - Job response handling
- `apps/ai/api/ai_services/gemini_chat_services.py` - Gemini integration
- `apps/ai/api/ai_services/anthropic_chat_services.py` - Claude integration
- `apps/ai/api/ai_services/openai_chat_services.py` - OpenAI integration

### External Resources

**AI Prompt Engineering**:
- [OpenAI Prompt Engineering Guide](https://platform.openai.com/docs/guides/prompt-engineering)
- [Anthropic Prompt Library](https://docs.anthropic.com/claude/prompt-library)
- [Google Gemini Best Practices](https://ai.google.dev/docs/prompt_best_practices)

**Django Development**:
- [Django REST Framework Documentation](https://www.django-rest-framework.org/)
- [Django Best Practices](https://docs.djangoproject.com/en/stable/topics/)

**Testing**:
- [pytest Documentation](https://docs.pytest.org/)
- [Django Testing Guide](https://docs.djangoproject.com/en/stable/topics/testing/)

---

## Revision History

| Version | Date | Author | Changes |
|---------|------|--------|---------|
| 1.0 | February 2026 | Immersio Dev Team | Initial comprehensive guide |

---

## Questions or Issues?

If you encounter issues not covered in this guide:

1. **Check existing implementations**: Review how `SKILLS_COURSE`, `READING_COURSE`, or `SHORTS_COURSE` handled similar situations
2. **Search the codebase**: Use `grep -r "pattern" apps/ai/` to find examples
3. **Review git history**: `git log --grep="usage type" --oneline` to see past changes
4. **Test incrementally**: Don't implement everything at once, test each step
5. **Ask for help**: Consult with team members who have added usage types before

---

**Remember**: The goal is consistency and maintainability. When in doubt, follow existing patterns and consult with the team. Good luck! 🚀
