import re
import unicodedata

from django.forms import ModelForm

from .models import wordsList


class wordsListForm(ModelForm):
    """Form definition for wordsList."""

    # Arabe : voyelles brèves (tashkeel), signes coraniques et tatweel à enlever
    ARABIC_MARKS = re.compile('[\u0610-\u061A\u064B-\u065F\u0670\u06D6-\u06ED\u0640]')

    def clean_word(self):
        word = self.cleaned_data.get('word').strip()
        if self.cleaned_data.get('lang') == 'A':
            return self.ARABIC_MARKS.sub('', unicodedata.normalize('NFC', word))
        return word.upper()

    # def clean_hint(self):
    #     if self.cleaned_data.get('difficulty') == 'H':
    #         return None
    #     else:
    #         return self.cleaned_data.get('hint')

    class Meta:
        """Meta definition for wordsListform."""

        model = wordsList
        fields = ('lang','word','definition','hint','difficulty')
