"""BS metrics calculations - the fun stuff."""

import re
from typing import Dict, List
from collections import Counter
import spacy
from textblob import TextBlob


class BSMetrics:
    """Calculate various BS metrics for meeting transcripts."""

    def __init__(self):
        """Initialize metrics calculator."""
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            print("Warning: spaCy model not found. Run: python -m spacy download en_core_web_sm")
            self.nlp = None

        # Average hourly rate for meeting participants (configurable)
        self.hourly_rate = 75  # dollars

    def calculate_information_density(self, text: str) -> Dict:
        """Calculate how much actual information is in the text.

        Args:
            text: Transcript text

        Returns:
            Information density metrics
        """
        if not self.nlp:
            return {'error': 'spaCy model not loaded'}

        doc = self.nlp(text)

        # Count substantive content
        entities = len(doc.ents)  # Named entities
        nouns = sum(1 for token in doc if token.pos_ == 'NOUN')
        verbs = sum(1 for token in doc if token.pos_ == 'VERB')
        numbers = sum(1 for token in doc if token.like_num)

        # Action items (sentences with modal verbs + verbs)
        action_items = self._extract_action_items(doc)

        # Decisions (sentences with decision keywords)
        decisions = self._extract_decisions(text)

        total_words = len([token for token in doc if not token.is_punct])
        total_sentences = len(list(doc.sents))

        # Information score (0-100)
        # More entities, nouns, verbs, numbers, actions = more information
        info_score = min(100, (
            (entities * 5) +
            (len(action_items) * 10) +
            (len(decisions) * 15) +
            (numbers * 3)
        ) / max(total_words / 100, 1))

        return {
            'info_score': info_score,
            'entities': entities,
            'action_items': len(action_items),
            'decisions': len(decisions),
            'substantive_words': nouns + verbs,
            'total_words': total_words,
            'action_items_list': action_items,
            'decisions_list': decisions
        }

    def _extract_action_items(self, doc) -> List[str]:
        """Extract action items from text.

        Args:
            doc: spaCy Doc object

        Returns:
            List of action items
        """
        action_items = []
        action_patterns = [
            r'\b(will|shall|must|should|need to|have to|going to)\s+\w+',
            r'\b(todo|to do|action item|task|deliverable)s?\b',
            r'\b(assign|responsible for|take charge|handle|complete)\b'
        ]

        for sent in doc.sents:
            sent_text = sent.text.strip()
            for pattern in action_patterns:
                if re.search(pattern, sent_text, re.IGNORECASE):
                    action_items.append(sent_text)
                    break

        return list(set(action_items))  # Remove duplicates

    def _extract_decisions(self, text: str) -> List[str]:
        """Extract decisions from text.

        Args:
            text: Transcript text

        Returns:
            List of decisions
        """
        decision_patterns = [
            r'we (decided|agreed|chose|selected|approved|rejected|will|won\'t)',
            r'(decision|conclusion|resolution|agreement):\s*(.+)',
            r'let\'s (go with|proceed with|move forward with|do)',
        ]

        decisions = []
        sentences = text.split('.')

        for sent in sentences:
            for pattern in decision_patterns:
                if re.search(pattern, sent, re.IGNORECASE):
                    decisions.append(sent.strip())
                    break

        return list(set(decisions))

    def calculate_email_score(self, duration_minutes: float, info_density: Dict) -> Dict:
        """Calculate 'Could've Been an Email' score.

        Args:
            duration_minutes: Meeting duration
            info_density: Information density metrics

        Returns:
            Email score and explanation
        """
        # Factors that increase email score:
        # 1. Low action items
        # 2. Low decisions
        # 3. High duration
        # 4. Low information density

        action_penalty = max(0, 30 - (info_density.get('action_items', 0) * 10))
        decision_penalty = max(0, 30 - (info_density.get('decisions', 0) * 10))
        duration_penalty = min(20, duration_minutes / 3)
        info_penalty = max(0, 20 - (info_density.get('info_score', 0) / 5))

        email_score = min(100, action_penalty + decision_penalty +
                         duration_penalty + info_penalty)

        # Generate snarky explanation
        if email_score >= 90:
            explanation = "This was definitely an email. Maybe even just a Slack message."
        elif email_score >= 70:
            explanation = "Probably should've been an email with a few bullet points."
        elif email_score >= 50:
            explanation = "Could've been an email, but a meeting wasn't totally unreasonable."
        else:
            explanation = "This meeting actually needed to happen. Rare!"

        return {
            'score': round(email_score, 1),
            'explanation': explanation,
            'action_items': info_density.get('action_items', 0),
            'decisions': info_density.get('decisions', 0),
            'duration_minutes': duration_minutes
        }

    def calculate_talk_to_action_ratio(self, text: str, duration_minutes: float) -> Dict:
        """Calculate ratio of talking to actual action items.

        Args:
            text: Transcript text
            duration_minutes: Meeting duration

        Returns:
            Talk-to-action metrics
        """
        word_count = len(text.split())
        info_density = self.calculate_information_density(text)
        action_items = info_density.get('action_items', 0)

        if action_items == 0:
            ratio = float('inf')
            ratio_str = "∞ (no action items!)"
            assessment = "All talk, no action. Classic."
        else:
            ratio = word_count / action_items
            ratio_str = f"{ratio:.0f}:1"

            if ratio > 1000:
                assessment = "Extremely high. This was mostly hot air."
            elif ratio > 500:
                assessment = "Very high. Lots of talking, little doing."
            elif ratio > 200:
                assessment = "Moderate. Could be more action-oriented."
            else:
                assessment = "Good! Decent action-to-talk ratio."

        return {
            'ratio': ratio,
            'ratio_string': ratio_str,
            'assessment': assessment,
            'words_per_action': ratio if action_items > 0 else word_count,
            'total_words': word_count,
            'action_items': action_items
        }

    def calculate_time_wasted(self, duration_minutes: float, info_density: Dict,
                             participant_count: int = 5) -> Dict:
        """Calculate time wasted and productivity cost.

        Args:
            duration_minutes: Meeting duration
            info_density: Information density metrics
            participant_count: Number of participants

        Returns:
            Time wasted metrics
        """
        info_score = info_density.get('info_score', 0)

        # Estimate actual useful time based on info score
        useful_percentage = info_score / 100
        useful_minutes = duration_minutes * useful_percentage
        wasted_minutes = duration_minutes - useful_minutes

        # Calculate cost
        total_hours = (duration_minutes / 60) * participant_count
        wasted_hours = (wasted_minutes / 60) * participant_count
        total_cost = total_hours * self.hourly_rate
        wasted_cost = wasted_hours * self.hourly_rate

        return {
            'total_duration_minutes': duration_minutes,
            'useful_minutes': round(useful_minutes, 1),
            'wasted_minutes': round(wasted_minutes, 1),
            'wasted_percentage': round((wasted_minutes / duration_minutes) * 100, 1),
            'participant_count': participant_count,
            'total_cost_dollars': round(total_cost, 2),
            'wasted_cost_dollars': round(wasted_cost, 2),
            'useful_cost_dollars': round(total_cost - wasted_cost, 2)
        }

    def analyze_sentiment(self, text: str) -> Dict:
        """Analyze sentiment of the meeting.

        Args:
            text: Transcript text

        Returns:
            Sentiment analysis
        """
        blob = TextBlob(text)
        polarity = blob.sentiment.polarity  # -1 to 1
        subjectivity = blob.sentiment.subjectivity  # 0 to 1

        # Interpret sentiment
        if polarity > 0.3:
            mood = "Positive - Team seems engaged"
        elif polarity > 0:
            mood = "Slightly positive"
        elif polarity > -0.3:
            mood = "Slightly negative - Some tension?"
        else:
            mood = "Negative - People were not happy"

        # Interpret subjectivity
        if subjectivity > 0.7:
            objectivity = "Very subjective - lots of opinions, few facts"
        elif subjectivity > 0.5:
            objectivity = "Somewhat subjective"
        else:
            objectivity = "Fairly objective - data-driven discussion"

        return {
            'polarity': round(polarity, 3),
            'subjectivity': round(subjectivity, 3),
            'mood': mood,
            'objectivity': objectivity
        }


def calculate_bs_metrics(transcript: str, duration_minutes: float,
                        participant_count: int = 5) -> Dict:
    """Calculate all BS metrics for a transcript.

    Args:
        transcript: Full meeting transcript
        duration_minutes: Duration of meeting
        participant_count: Number of participants

    Returns:
        Complete metrics dictionary
    """
    metrics = BSMetrics()

    info_density = metrics.calculate_information_density(transcript)
    email_score = metrics.calculate_email_score(duration_minutes, info_density)
    talk_ratio = metrics.calculate_talk_to_action_ratio(transcript, duration_minutes)
    time_wasted = metrics.calculate_time_wasted(duration_minutes, info_density,
                                                participant_count)
    sentiment = metrics.analyze_sentiment(transcript)

    return {
        'information_density': info_density,
        'email_score': email_score,
        'talk_to_action_ratio': talk_ratio,
        'time_wasted': time_wasted,
        'sentiment': sentiment,
        'duration_minutes': duration_minutes,
        'participant_count': participant_count
    }
