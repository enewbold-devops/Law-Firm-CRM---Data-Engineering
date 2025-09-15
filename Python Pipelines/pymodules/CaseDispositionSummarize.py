import pandas as pd


class DispositionSummarizer:
    def _clean_text(self, s):
        if s is None:
            return ""
        # s = str(s).replace('\n', ' ')
        return " ".join(str(s).split())

    def summarize_list(self, items):
        if not items:
            return None
        parts = []
        for entry in items:
            date = self._clean_text(entry.get("Date"))
            desc = self._clean_text(entry.get("Type_Description"))
            reason = self._clean_text(entry.get("Amended_Reason"))
            parts.append(f"{date}: {desc} ({reason})" if reason else f"{date}: {desc}")
        return " | ".join(parts)

    def summarize_components(self, components):
        if not components:
            return ""
        texts = [self._clean_text(c.get("Component_Text")) for c in components]
        return " ".join([t for t in texts if t])

    def summarize_sentence_list(self, sentences):
        if not sentences:
            return None
        rows = []
        for s in sentences:
            date = self._clean_text(s.get("Date"))
            s_type = self._clean_text(s.get("Type_Description"))
            judge = self._clean_text(s.get("Judge"))
            reason = self._clean_text(s.get("Amended_Reason"))
            comp_para = self.summarize_components(s.get("ComponentList", []))

            bits = []
            if s_type:
                bits.append(f"{date}: {s_type}" if date else s_type)
            if judge:
                bits.append(f"Judge: {judge}")
            if reason:
                bits.append(f"Reason: {reason}")
            if comp_para:
                bits.append(f"Components: {comp_para}")

            if bits:
                rows.append(" | ".join(bits))

        return " | ".join(rows) if rows else None

