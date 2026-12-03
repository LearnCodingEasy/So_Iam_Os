from django.conf import settings
from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    initial = True
    dependencies = [
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
        ("goals", "0003_rename_goals_goal_user_cat_status_idx_goals_goal_user_id_500d12_idx_and_more"),
        ("projects", "0001_initial"),
    ]
    operations = [
        migrations.CreateModel(
            name="Idea",
            fields=[
                ("id", models.BigAutoField(auto_created=True, primary_key=True, serialize=False, verbose_name="ID")),
                ("title", models.CharField(max_length=255)),
                ("description", models.TextField(blank=True)),
                ("category", models.CharField(blank=True, max_length=80)),
                ("status", models.CharField(choices=[("draft", "Draft"), ("exploring", "Exploring"), ("validated", "Validated"), ("converted", "Converted"), ("rejected", "Rejected"), ("archived", "Archived")], default="draft", max_length=20)),
                ("priority", models.CharField(choices=[("low", "Low"), ("medium", "Medium"), ("high", "High"), ("critical", "Critical")], default="medium", max_length=20)),
                ("tags", models.JSONField(blank=True, default=list)),
                ("source", models.CharField(blank=True, max_length=255)),
                ("source_url", models.URLField(blank=True)),
                ("notes", models.TextField(blank=True)),
                ("evaluation", models.JSONField(blank=True, default=dict)),
                ("ai_proposal", models.JSONField(blank=True, default=dict)),
                ("development_history", models.JSONField(blank=True, default=list)),
                ("archived_at", models.DateTimeField(blank=True, null=True)),
                ("converted_at", models.DateTimeField(blank=True, null=True)),
                ("created_at", models.DateTimeField(auto_now_add=True)),
                ("updated_at", models.DateTimeField(auto_now=True)),
                ("goal", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="source_ideas", to="goals.goal")),
                ("project", models.ForeignKey(blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL, related_name="source_ideas", to="projects.project")),
                ("user", models.ForeignKey(on_delete=django.db.models.deletion.CASCADE, related_name="ideas", to=settings.AUTH_USER_MODEL)),
            ],
            options={"ordering": ["-updated_at", "-id"]},
        ),
        migrations.AddIndex(
            model_name="idea",
            index=models.Index(fields=["user", "status"], name="ideas_idea_user_id_2f6f4b_idx"),
        ),
        migrations.AddIndex(
            model_name="idea",
            index=models.Index(fields=["user", "priority"], name="ideas_idea_user_id_0b8a1c_idx"),
        ),
        migrations.AddIndex(
            model_name="idea",
            index=models.Index(fields=["user", "-updated_at"], name="ideas_idea_user_id_8d9e1a_idx"),
        ),
    ]
