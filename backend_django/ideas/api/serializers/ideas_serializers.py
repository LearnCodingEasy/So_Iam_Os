from rest_framework import serializers
from ideas.models import Idea


class IdeaSerializer(serializers.ModelSerializer):
    status_display = serializers.CharField(source="get_status_display", read_only=True)
    priority_display = serializers.CharField(source="get_priority_display", read_only=True)

    class Meta:
        model = Idea
        fields = [
            "id", "title", "description", "category", "status", "status_display",
            "priority", "priority_display", "tags", "source", "source_url", "notes",
            "evaluation", "ai_proposal", "development_history", "goal", "project",
            "archived_at", "converted_at", "created_at", "updated_at",
        ]
        read_only_fields = [
            "id", "status_display", "priority_display", "ai_proposal",
            "development_history", "goal", "project", "archived_at",
            "converted_at", "created_at", "updated_at",
        ]


    def validate_status(self, value):
        current = getattr(self.instance, "status", None)
        if value in {Idea.Status.CONVERTED, Idea.Status.ARCHIVED} and current != value:
            raise serializers.ValidationError(
                "Use the dedicated conversion or archive action for this status."
            )
        if current in {Idea.Status.CONVERTED, Idea.Status.ARCHIVED} and value != current:
            raise serializers.ValidationError(
                "Use the dedicated lifecycle action to change this status."
            )
        return value

    def validate_tags(self, value):
        if not isinstance(value, list) or any(not isinstance(item, str) for item in value):
            raise serializers.ValidationError("Tags must be a list of strings.")
        cleaned = list(dict.fromkeys(item.strip() for item in value if item.strip()))
        if len(cleaned) > 50 or any(len(item) > 60 for item in cleaned):
            raise serializers.ValidationError("Provide at most 50 tags, each no longer than 60 characters.")
        return cleaned

    def validate_evaluation(self, value):
        if not isinstance(value, dict):
            raise serializers.ValidationError("Evaluation must be an object.")
        allowed = {
            "value", "feasibility", "cost", "required_skills",
            "resources", "difficulty", "risks", "potential_benefits",
            "business_potential", "summary",
        }
        unknown = set(value) - allowed
        if unknown:
            raise serializers.ValidationError(
                f"Unsupported evaluation keys: {', '.join(sorted(unknown))}."
            )
        for key in allowed - {"summary"}:
            if key in value and value[key] is not None:
                try:
                    score = int(value[key])
                except (TypeError, ValueError):
                    raise serializers.ValidationError({key: "Score must be an integer from 1 to 5."})
                if score < 1 or score > 5:
                    raise serializers.ValidationError({key: "Score must be between 1 and 5."})
                value[key] = score
        if "summary" in value and not isinstance(value["summary"], str):
            raise serializers.ValidationError({"summary": "Summary must be text."})
        return value
