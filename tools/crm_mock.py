"""Mock CRM simulating HubSpot with South African insurance leads."""
from datetime import datetime
from typing import List, Dict
from schemas.models import CRMContact


class CRMMock:
    """Mock HubSpot CRM for testing with South African insurance leads."""

    def __init__(self):
        """Initialize with 8 mock CRMContact objects."""
        self.contacts: List[CRMContact] = [
            CRMContact(
                id="c001",
                name="Thabo Nkosi",
                email="thabo.nkosi@gmail.com",
                segment="Young Professionals"
            ),
            CRMContact(
                id="c002",
                name="Sarah van der Merwe",
                email="sarah.vdm@outlook.com",
                segment="Young Professionals"
            ),
            CRMContact(
                id="c003",
                name="Priya Pillay",
                email="priya.pillay@webmail.co.za",
                segment="Young Professionals"
            ),
            CRMContact(
                id="c004",
                name="Johan Botha",
                email="johan.botha@gmail.com",
                segment="Homeowners"
            ),
            CRMContact(
                id="c005",
                name="Nomsa Dlamini",
                email="nomsa.dlamini@yahoo.com",
                segment="Homeowners"
            ),
            CRMContact(
                id="c006",
                name="Riaan Steenkamp",
                email="riaan.steenkamp@webmail.co.za",
                segment="Homeowners"
            ),
            CRMContact(
                id="c007",
                name="Ayesha Moosa",
                email="ayesha.moosa@gmail.com",
                segment="Retirees"
            ),
            CRMContact(
                id="c008",
                name="David Mahlangu",
                email="david.mahlangu@outlook.com",
                segment="Retirees"
            )
        ]
        print("[CRM] Mock connected — 8 contacts loaded")

    def get_contacts_by_segment(self, segment: str) -> List[CRMContact]:
        """Return all contacts matching the segment name."""
        return [c for c in self.contacts if c.segment == segment]

    def get_all_contacts(self) -> List[CRMContact]:
        """Return all contacts."""
        return self.contacts

    def enroll_in_sequence(self, contact_id: str, sequence_name: str) -> bool:
        """Enroll a contact in a sequence."""
        for contact in self.contacts:
            if contact.id == contact_id:
                contact.enrolled_in_sequence = True
                contact.enrolled_at = datetime.utcnow().isoformat()
                print(
                    f"[CRM] Enrolled {contact.name} in '{sequence_name}' sequence"
                )
                return True
        return False

    def enroll_segment(self, segment: str, sequence_name: str) -> int:
        """Enroll all contacts in a segment. Returns count enrolled."""
        segment_contacts = self.get_contacts_by_segment(segment)
        for contact in segment_contacts:
            self.enroll_in_sequence(contact.id, sequence_name)
        return len(segment_contacts)

    def get_enrollment_report(self) -> Dict:
        """Return enrollment statistics."""
        enrolled = sum(1 for c in self.contacts if c.enrolled_in_sequence)
        not_enrolled = len(self.contacts) - enrolled

        # Count by segment
        by_segment: Dict[str, int] = {}
        for contact in self.contacts:
            if contact.enrolled_in_sequence:
                by_segment[contact.segment] = by_segment.get(contact.segment, 0) + 1

        return {
            "total_contacts": len(self.contacts),
            "enrolled": enrolled,
            "not_enrolled": not_enrolled,
            "by_segment": by_segment
        }
