# Preview deployment procedure

The frozen scope was deployed to eqac.local on 16 December 2026 with explicit user confirmation, following the steps below. Repeat them for later updates. Preserve site navigation preferences and apply no global sidebar conversion.

## Scope and controls

Production preview requires explicit site-owner authorization. Operational financial use still needs professional review, policy confirmation and acceptance testing. A schema migration can apply pending migrations of every installed app. Do not add synthetic data to the production site. No native link fields or purchase enrollment are part of a preview. The EQAC voucher hooks return without performing any lookup unless the site opts in with the integer eqac_native_posting set to 1.

1. Confirm the hostname, installed apps, setup state, site access, working tree and backup storage. Confirm the preview window. Verify the change on isolated sites first.
2. After authorization, run from the bench root. Keep the backup under a new private folder outside the public site path. Confirm adequate free space and protect the site configuration and encryption keys.

```bash
umask 077
backup_dir="$(mktemp -d "$HOME/eqac-preview-backup.XXXXXXXX")"
bench --site eqac.local backup --with-files --ignore-backup-conf --backup-path "$backup_dir"
```

3. Check the database dump with gzip -t and inspect the contents of the two file archives with tar -tf. Check that the configuration backup parses and is protected. Record checksums. Do not proceed on incomplete evidence. Preserve the software revisions and local EQAC source snapshot alongside the backup.
4. In the approved window, put the site in maintenance mode if it was previously serving requests. Run the normal migration. Never skip failing patches. Clear cache. Return the site to its prior service state after checks. Use the configured process manager for a reload only when required and in scope.

```bash
bench --site eqac.local set-maintenance-mode on
bench --site eqac.local migrate
bench --site eqac.local clear-cache
bench --site eqac.local set-maintenance-mode off
```

5. Verify the intended DocTypes, report registrations, workspace and role visibility. Confirm the core posting integration remains off. Check existing records and HTTP response, then provide the verified Desk route to authorized staff. Record what was tested. Do not create financial transactions for a production smoke test.
6. On failure, preserve logs and backup evidence. Diagnose on an isolated restore before considering rollback. A production restore or destructive operation requires explicit authorization. Restore the matched database, private files, public files, configuration and source versions together and verify availability and financial totals before reopening.
