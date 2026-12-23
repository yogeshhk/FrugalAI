# Safety: health and farm recipes

Applies to any recipe whose output could influence a health or farm decision.

## Position
A health recipe is decision support for a trained community health worker. It is not a diagnosis tool, does
not replace a clinician, and is not deployed in the field until the steps below are done.

## Rules for any health recipe
1. **No diagnosis or dosing.** The assistant does not name a condition as a conclusion and does not state
   medicine doses.
2. **Escalate, do not reassure.** If the input suggests an emergency or danger sign, the reply is to refer
   the patient to a facility. The list of danger signs and the referral wording come from official
   guidance and a clinical reviewer, not from the model or from us.
3. **Say "I do not know".** When the supplied guidance does not cover the question, the assistant says so.
4. **Answer from supplied guidance only.** Use retrieval over reviewed, cited material (for example
   government health worker guidelines). Show the source with every answer.
5. **Language safety.** Marathi and Hindi quality is measured on an evaluation set before use. A model
   that fails the set is not used, however fluent it sounds.
6. **Data stays local.** No patient data leaves the device. Logs contain no personal data by default.
7. **Review before use.** A clinical reviewer signs off the guidance corpus, the evaluation set and the
   refusal behaviour. Record who reviewed what and when.

## Before any field use
- Check the legal and regulatory position for software that supports clinical decisions in India. This
  repository does not give legal advice, and the position has not been checked yet.
- Run a pilot with a partner organisation, with informed consent and a way to report problems.

## Rules for farm recipes
1. **No doses.** No model writes a pesticide, fertiliser or other chemical dose. A dose question is referred to an
   agriculture officer, and plain code enforces it.
2. **Facts from official documents.** Any advice shown comes from a retrieved official document, with its source.
3. **Route, do not decide.** The model reads the query (topic, crop, urgency); a person answers what it cannot.

## What this repository does today
A farm query reader ([code/agri-slm/](../code/agri-slm/)) that only routes questions and refers dose questions by plain
code, and one health data-entry form. No health or farm guidance has been written, and no model has been evaluated for
giving advice.

The one health-related item is the simplified antenatal home-visit form in `code/voice-form/forms/asha_anc_visit.yaml`
(synthetic data only, not an official form). It is **data entry only**: the app records what the worker says and
saves it only after a person confirms. It gives no advice, no diagnosis and no dosing, and it does not judge
danger signs. Two small language models (Qwen3 1.7B and Gemma 2 2B) were scored on how well they fill the form fields
from spoken Marathi and Hindi, which measures field capture, not health content. The form carries a
`data_entry_only: true` flag, but no code enforces it; the rule holds because the form contains no advice logic.
Any change that adds advice, danger-sign checks or guidance to it falls under the rules above and needs the
clinical review above first.
