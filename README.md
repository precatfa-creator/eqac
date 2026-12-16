### EQAC

[Resume EQAC development — agent handoff](docs/public_finance/HANDOFF.md)

Arabic public finance workflows for Frappe and ERPNext v16.

### Installation

Use a Frappe v16 bench with ERPNext installed on the target site. Replace SITE with the site name.

```bash
cd $PATH_TO_YOUR_BENCH
bench get-app --branch main https://github.com/precatfa-creator/eqac.git
bench --site SITE install-app eqac
bench build --app eqac
```

### Training data

As an administrator with the required creation and profile submission permissions, open **إعدادات المالية → ملف الإعداد المالي → إنشاء بيانات تجريبية**. Confirm to create a separate EQDM company, standard accounts, a training department, a submitted five-chapter profile, a draft proposal and two private CSV attachments. An existing site needs an unrestricted fiscal year covering today. If there are no fiscal years, the action creates the current calendar year. Repeating the action reopens the demo. Installation never seeds automatically.

See the [Arabic manual](eqac/public/manual/index.html) at `/assets/eqac/manual/index.html#demo` on your site and the [deployment guide](docs/public_finance/DEPLOYMENT_GUIDE.md).

### Contributing

This app uses `pre-commit` for code formatting and linting. Please [install pre-commit](https://pre-commit.com/#installation) and enable it for this repository:

```bash
cd apps/eqac
pre-commit install
```

Pre-commit is configured to use the following tools for checking and formatting your code:

- ruff
- eslint
- prettier
- pyupgrade

### License

mit
# eqac
