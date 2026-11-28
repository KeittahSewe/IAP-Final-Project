"""
Phase 7: every expense and budget now belongs to a user.

Rows saved before accounts existed have no owner. They are given to the
first superuser (or the first user) so nothing is lost. If there are no
users at all yet, those old rows are removed, because the user field is
about to become required.
"""
import django.db.models.deletion
from django.conf import settings
from django.db import migrations, models


def give_old_rows_an_owner(apps, schema_editor):
    User = apps.get_model(*settings.AUTH_USER_MODEL.split("."))
    Expense = apps.get_model("expenses", "Expense")
    MonthlyBudget = apps.get_model("expenses", "MonthlyBudget")

    owner = (
        User.objects.filter(is_superuser=True).order_by("pk").first()
        or User.objects.order_by("pk").first()
    )
    if owner:
        Expense.objects.filter(user__isnull=True).update(user=owner)
        MonthlyBudget.objects.filter(user__isnull=True).update(user=owner)
    else:
        Expense.objects.filter(user__isnull=True).delete()
        MonthlyBudget.objects.filter(user__isnull=True).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("expenses", "0001_initial"),
        migrations.swappable_dependency(settings.AUTH_USER_MODEL),
    ]

    operations = [
        migrations.RemoveConstraint(model_name="monthlybudget", name="one_budget_per_month"),
        migrations.AddField(
            model_name="expense",
            name="user",
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="expenses",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.AddField(
            model_name="monthlybudget",
            name="user",
            field=models.ForeignKey(
                null=True,
                on_delete=django.db.models.deletion.CASCADE,
                related_name="budgets",
                to=settings.AUTH_USER_MODEL,
            ),
        ),
        migrations.RunPython(give_old_rows_an_owner, migrations.RunPython.noop),
    ]
