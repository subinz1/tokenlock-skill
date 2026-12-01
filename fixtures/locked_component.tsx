// The same component refactored to conform 100% to TokenLock standards
import React from 'react';

export const LockedUserCard = ({ user }: { user: { name: string; email: string } }) => {
  return (
    <div className="p-4 m-2 bg-card rounded-lg border border-border shadow-sm">
      <h3 className="text-lg font-bold text-foreground">{user.name}</h3>
      <p className="text-sm text-muted-foreground mt-1">{user.email}</p>
      <div className="mt-3 flex gap-2">
        <button className="px-3.5 py-1.5 bg-primary text-primary-foreground rounded-md text-xs font-medium">
          Edit Profile
        </button>
      </div>
    </div>
  );
};
