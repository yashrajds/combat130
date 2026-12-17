# Security and responsible use

COMBAT130 is early-stage software and must not be treated as a replacement for Microsoft Defender or another established endpoint protection product. The initial signature database is empty unless an operator provides entries. The initial heuristics are limited structural checks and can miss threats or flag unusual files.

The scanner reads files as data and never executes them. It avoids following symbolic links and Windows reparse points during recursive traversal, reports ordinary access errors, and streams content for hashing. The user-mode vault is not encrypted and does not defend against the same user's deliberate access, local administrators, alternate hard links, or a compromised account. Results are informational; review findings before taking action. Do not use this project to disable or bypass security controls.

Report vulnerabilities privately to the maintainers once a security contact is established. Do not include malware samples or personal data in public issues. EICAR is the recommended harmless detection test when signature support is exercised with an appropriately sourced test signature.
