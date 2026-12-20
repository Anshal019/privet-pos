import { useRef, type ReactNode, type ButtonHTMLAttributes } from "react";
export function Button({
  children,
  ...props
}: ButtonHTMLAttributes<HTMLButtonElement>) {
  return (
    <button type="button" {...props}>
      {children}
    </button>
  );
}
export function Notice({
  children,
  error = false,
}: {
  children: ReactNode;
  error?: boolean;
}) {
  return (
    <div
      className={error ? "notice error" : "notice"}
      role={error ? "alert" : "status"}
      aria-atomic="true"
    >
      {children}
    </div>
  );
}
export function Confirm({
  disabled,
  onConfirm,
}: {
  disabled: boolean;
  onConfirm: () => void;
}) {
  const dialog = useRef<HTMLDialogElement>(null);
  return (
    <>
      <Button disabled={disabled} onClick={() => dialog.current?.showModal()}>
        Clear preview
      </Button>
      <dialog
        ref={dialog}
        aria-labelledby="confirm-title"
        aria-describedby="confirm-description"
        onKeyDown={(event) => {
          if (event.key !== "Tab") return;
          const buttons =
            dialog.current?.querySelectorAll<HTMLButtonElement>("button");
          if (!buttons?.length) return;
          const first = buttons[0];
          const last = buttons[buttons.length - 1];
          if (event.shiftKey && document.activeElement === first) {
            event.preventDefault();
            last.focus();
          } else if (!event.shiftKey && document.activeElement === last) {
            event.preventDefault();
            first.focus();
          }
        }}
      >
        <h2 id="confirm-title">Clear this preview?</h2>
        <p id="confirm-description">All practice items will be removed.</p>
        <form method="dialog">
          <Button autoFocus onClick={() => dialog.current?.close()}>
            Keep items
          </Button>
          <Button
            className="danger"
            onClick={() => {
              onConfirm();
              dialog.current?.close();
            }}
          >
            Clear items
          </Button>
        </form>
      </dialog>
    </>
  );
}
