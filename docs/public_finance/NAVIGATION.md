# Finance navigation and budget chapters

## Frappe 16

Reviewed the [v16 navigation migration guide](https://docs.frappe.io/framework/user/en/desk/navigation/migrating-to-the-new-navigation) and installed Frappe revision e3c5247fff. The app-root Dock points to the EQAC module Sidebar. The first Sidebar link opens the dashboard. The app workspace remains at /desk/eqac/public-financial-management. Its stable identity preserves existing links. The Arabic display label is المالية. Grouped workspace shortcuts cover planning and execution, revenue, treasury and setup. Keep site and user customizations intact. No global navigation switch or sidebar conversion was run.

## Chapter selection

From ملف الإعداد المالي open a new draft and choose إضافة أبواب الميزانية. Enter the entity-approved codes only for applicable chapters. The suggested names follow build.md section 5. No statutory assumption or official item code is supplied. Add the child items with their parent codes and map each leaf to a company account. Additional groups can be entered manually. Existing profiles retain their original classification.

[Arabic flow](diagrams/chapters.html)

الموقف المالي حسب الأبواب sums the same readable event balances as the budget position report, by classification version, root code and currency. A standalone leaf is explicitly unassigned. Amounts from different profile versions remain separate. This report is a summary. See [Budget Explorer](BUDGET_EXPLORER.md) for interactive expansion and earlier cutoffs. Full historical reconstruction remains open.

## Disposable browser checks

Use scripts/seed_report_preview.py from the lab root with env/bin/python only once on an empty test-clean.local after creating the isolated preview user. This deliberately commits a synthetic 2026 company, proposal and appropriation. The test allocation is a standalone training item. The existing suite uses separate 2096 data and rolls back. Seed the separate 2025 example as described in BUDGET_EXPLORER.md before running the browser suite. With the isolated server on loopback port 18476 and Playwright available on NODE_PATH, run node apps/eqac/scripts/check_navigation.cjs from the lab root. Never copy credentials into evidence.

## دليل المستخدم • الإصدار الثاني

```mermaid
flowchart TD
 A[المالية] --> B[مساحة العمل]
 A --> C[الشريط الجانبي]
 C --> D[لوحة القيادة]
 C --> E[روابط مباشرة وست مجموعات]
 B --> F[أربع مجموعات في الموقع وست في التدريب]
 E --> G[قائمة السجلات]
 F --> G
 G --> H[نموذج مقسّم إلى أقسام]
 E --> I[التقارير]
 F --> I
```

## الربط بملف الإعداد المالي

```mermaid
flowchart TD
 A[اختيار ملف مقدّم] --> B[مطابقة الجهة والسنة وتاريخ السريان]
 C[اختيار مقترح مقدّم للاعتماد] --> D[تعبئة القسم والملف والجهة والسنة عند الفراغ]
 D --> B
 B -->|مطابق| E[تعبئة الجهة والسنة عند الفراغ]
 B -->|غير مطابق| F[إزالة الرابط ومراجعة النطاق]
 E --> G[إدخال التاريخ والمبالغ ومراجعة البنود]
 G --> H[تحقق الخادم عند الحفظ]
```

## البيانات التجريبية والروابط

```mermaid
flowchart TD
 S[إعدادات المالية] --> L[قائمة ملف الإعداد المالي]
 L --> D[إنشاء بيانات تجريبية]
 D --> C[جهة تدريبية مستقلة EQDM]
 C --> P[ملف مقدّم مع مرفق التصنيف]
 P --> B[مسودة مقترح مع مرفق المبالغ]
 P --> K[البنود النهائية فقط]
 K --> B
 B --> R[مراجعة مستقلة]
 R --> A[اختيار بنود المقترح في الاعتماد]
 A --> E[حركات التنفيذ]
 E --> F[الحركات المرتبطة]
 G[ربط الإيراد] --> H[إيصالات التحصيل]
```

يتوقف إنشاء البيانات عند مسودة المقترح. تبيّن بقية الأسهم مسارات العمل والروابط المتاحة للمستخدم المخوّل.
