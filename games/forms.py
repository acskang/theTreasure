from django.contrib.auth.models import User
from django import forms
from django.db.models import Q

from .models import Game, Hint, JigsawHintTemplate, Treasure, TreasureImage, TreasureReferencePhoto

class SignUpForm(forms.Form):
    username = forms.CharField(label="username", max_length=150, strip=False)
    password = forms.CharField(label="password", widget=forms.PasswordInput)

    def clean_username(self):
        username = self.cleaned_data["username"]
        if User.objects.filter(username=username).exists():
            raise forms.ValidationError("이미 사용 중인 username입니다.")
        return username

    def save(self):
        return User.objects.create_user(
            username=self.cleaned_data["username"],
            password=self.cleaned_data["password"],
        )


class GameForm(forms.ModelForm):
    first_hint_jigsaw_template = forms.ModelChoiceField(
        queryset=JigsawHintTemplate.objects.none(),
        required=True,
        label="퀘스트 맵",
        help_text="Maps 화면에서 먼저 만든 퀘스트 맵을 선택하세요. 연결된 Voucher가 퀘스트에 자동 연결됩니다.",
    )

    class Meta:
        model = Game
        fields = ("title", "description", "participation_type", "max_explorers", "audience_enabled")

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None:
            self.fields["first_hint_jigsaw_template"].queryset = JigsawHintTemplate.objects.filter(
                created_by=user,
                status=JigsawHintTemplate.Status.CONFIRMED,
                voucher__isnull=False,
                voucher__game__isnull=True,
                hints__isnull=True,
            ).select_related("voucher").order_by("-created_at")


class TreasureForm(forms.ModelForm):
    class Meta:
        model = Treasure
        fields = (
            "treasure_image",
            "title",
            "description",
            "estimated_value",
            "expires_days",
            "certificate_image",
        )
        labels = {
            "treasure_image": "보물",
            "certificate_image": "인증서 이미지",
        }
        help_texts = {
            "treasure_image": "먼저 보물 이미지 관리 화면에서 등록한 이미지만 선택할 수 있습니다.",
            "certificate_image": "Explorer에게 발급되는 인증서에 사용할 이미지입니다.",
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["treasure_image"].required = True
        self.fields["treasure_image"].empty_label = "등록된 보물 이미지를 선택하세요"
        self.fields["treasure_image"].queryset = TreasureImage.objects.none()
        if user is not None:
            self.fields["treasure_image"].queryset = TreasureImage.objects.filter(
                created_by=user,
                certificate_template__isnull=True,
            ).order_by("-created_at")


class TreasureImageForm(forms.ModelForm):
    class Meta:
        model = TreasureImage
        fields = ("title", "image", "note")
        labels = {
            "title": "제목",
            "image": "보물 이미지",
            "note": "메모",
        }
        help_texts = {
            "image": "보물을 숨기기 전에 촬영한 기준 사진입니다. Explorer/Audience에게 직접 공개되지 않습니다.",
        }
        widgets = {
            "note": forms.Textarea(attrs={"rows": 4}),
        }


class TreasureReferencePhotoForm(forms.ModelForm):
    class Meta:
        model = TreasureReferencePhoto
        fields = ("image", "note")
        labels = {
            "image": "보물 기준 사진",
            "note": "기준 사진 메모",
        }
        help_texts = {
            "image": "Host만 볼 수 있는 자동 검증용 기준 사진입니다.",
            "note": "촬영 위치나 각도처럼 Host가 참고할 메모를 남길 수 있습니다.",
        }
        widgets = {
            "note": forms.Textarea(attrs={"rows": 3}),
        }


class HintForm(forms.ModelForm):
    jigsaw_template = forms.ModelChoiceField(
        queryset=JigsawHintTemplate.objects.none(),
        required=False,
        label="직소퍼즐 힌트 템플릿",
        help_text="CONFIRMED 상태의 템플릿을 선택하면 최종 조각 이미지가 힌트 이미지로 복사됩니다.",
    )

    class Meta:
        model = Hint
        fields = ("title", "content_text", "image", "hint_type")

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        if user is not None:
            self.fields["jigsaw_template"].queryset = JigsawHintTemplate.objects.filter(
                created_by=user,
                status=JigsawHintTemplate.Status.CONFIRMED,
            )

    def clean(self):
        cleaned_data = super().clean()
        hint_type = cleaned_data.get("hint_type")
        content_text = cleaned_data.get("content_text")
        image = cleaned_data.get("image")
        jigsaw_template = cleaned_data.get("jigsaw_template")
        if image and jigsaw_template:
            self.add_error("image", "직접 이미지 업로드와 직소퍼즐 템플릿은 동시에 사용할 수 없습니다.")
            self.add_error("jigsaw_template", "직접 이미지 업로드와 직소퍼즐 템플릿 중 하나만 선택하세요.")
        if hint_type in [Hint.HintType.TEXT, Hint.HintType.TEXT_IMAGE] and not content_text:
            self.add_error("content_text", "텍스트 힌트 내용이 필요합니다.")
        if hint_type in [Hint.HintType.IMAGE, Hint.HintType.TEXT_IMAGE] and not image and not jigsaw_template:
            self.add_error("image", "이미지 힌트 파일이 필요합니다.")
        return cleaned_data


class JigsawHintTemplateForm(forms.ModelForm):
    class Meta:
        model = JigsawHintTemplate
        fields = ("voucher", "title", "original_image", "grid_size")
        labels = {
            "voucher": "Voucher",
        }
        help_texts = {
            "voucher": "이 퀘스트 맵과 1:1로 연결할 Voucher를 선택하세요.",
        }

    def __init__(self, *args, user=None, **kwargs):
        super().__init__(*args, **kwargs)
        self.fields["voucher"].required = True
        self.fields["voucher"].empty_label = "Voucher를 선택하세요"
        self.fields["voucher"].queryset = Treasure.objects.none()
        if user is not None:
            self.fields["voucher"].queryset = Treasure.objects.filter(
                Q(created_by=user) | Q(created_by__isnull=True, game__host=user),
                quest_map__isnull=True,
            ).order_by("-created_at")


class HintResponseForm(forms.ModelForm):
    class Meta:
        model = Hint
        fields = ("title", "content_text", "image", "hint_type")

    def clean(self):
        cleaned_data = super().clean()
        hint_type = cleaned_data.get("hint_type")
        content_text = cleaned_data.get("content_text")
        image = cleaned_data.get("image")
        if hint_type in [Hint.HintType.TEXT, Hint.HintType.TEXT_IMAGE] and not content_text:
            self.add_error("content_text", "텍스트 힌트 내용이 필요합니다.")
        if hint_type in [Hint.HintType.IMAGE, Hint.HintType.TEXT_IMAGE] and not image and not jigsaw_template:
            self.add_error("image", "이미지 힌트 파일이 필요합니다.")
        return cleaned_data
