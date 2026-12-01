// Real-world example of typical AI-generated component with design token drift
import React from 'react';

export const SloppyUserCard = ({ user }: { user: { name: string; email: string } }) => {
  return (
    <div className="p-[14px] m-[7px] bg-[#FFFFFF] rounded-[9px] border border-[#E2E8F0] shadow-sm">
      <h3 className="text-[17px] font-bold text-[#0F172A]">{user.name}</h3>
      <p className="text-[13px] text-[#64748B] mt-[3px]">{user.email}</p>
      <div className="mt-[11px] flex gap-[9px]">
        {/* Reinvented button with hardcoded hex instead of design system <Button> */}
        <button className="px-[13px] py-[6px] bg-[#2563EB] text-[#FFFFFF] rounded-[5px] text-[12px]">
          Edit Profile
        </button>
      </div>
    </div>
  );
};
