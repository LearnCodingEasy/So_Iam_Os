from django.db import migrations, models
import django.db.models.deletion


class Migration(migrations.Migration):
    dependencies = [
        ("marketing", "0001_initial"),
        ("ideas", "0001_initial"),
        ("projects", "0001_initial"),
    ]
    operations = [
        migrations.AddField(
            model_name="marketingcontent",
            name="idea",
            field=models.ForeignKey(
                blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL,
                related_name="marketing_contents", to="ideas.idea",
            ),
        ),
        migrations.AddField(
            model_name="marketingcontent",
            name="project",
            field=models.ForeignKey(
                blank=True, null=True, on_delete=django.db.models.deletion.SET_NULL,
                related_name="marketing_contents", to="projects.project",
            ),
        ),
    ]
