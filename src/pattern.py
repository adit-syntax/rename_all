"""Pattern processing for filename formatting."""

from typing import Optional, Tuple


def sanitize_filename(name: str) -> str:
    """
    Sanitize filename to be filesystem-safe.
    
    Maps unsafe characters to safe alternatives:
    - / → -
    - \\ → -
    - : → -
    - * → -
    - ? → -
    - " → -
    - < → -
    - > → -
    - | → -
    
    Args:
        name: The filename to sanitize
        
    Returns:
        Sanitized filename safe for all filesystems
    """
    if not name:
        return ""
    
    # Map of unsafe characters to safe replacements
    unsafe_chars = {
        '/': '-',
        '\\': '-',
        ':': '-',
        '*': '-',
        '?': '-',
        '"': '-',
        '<': '-',
        '>': '-',
        '|': '-'
    }
    
    # Replace each unsafe character
    sanitized = name
    for unsafe, safe in unsafe_chars.items():
        sanitized = sanitized.replace(unsafe, safe)
    
    # Handle edge case: if result is empty or only whitespace, return a default
    if not sanitized.strip():
        return "file"
    
    return sanitized


class PatternProcessor:
    """Handles pattern-based filename formatting."""
    
    def split_name_extension(self, filename: str) -> Tuple[str, str]:
        """
        Split filename into name and extension parts.
        
        Args:
            filename: The filename to split
            
        Returns:
            Tuple of (name, extension) where extension includes the dot
        """
        if '.' not in filename:
            return filename, ""
        
        # Handle files that start with a dot (hidden files)
        if filename.startswith('.') and filename.count('.') == 1:
            return filename, ""
        
        # Split at the last dot
        parts = filename.rsplit('.', 1)
        return parts[0], '.' + parts[1]
    
    def format_number(self, num: int, padding: int) -> str:
        """
        Format a number with specified padding.
        
        Args:
            num: The number to format
            padding: Minimum width with leading zeros
            
        Returns:
            Formatted number string with leading zeros if needed
        """
        return str(num).zfill(padding)
    
    def apply_pattern(
        self,
        original_name: str,
        prefix: Optional[str] = None,
        suffix: Optional[str] = None,
        number: Optional[int] = None,
        padding: int = 2
    ) -> str:
        """
        Apply pattern components to generate new filename.
        
        Args:
            original_name: The original filename
            prefix: Optional prefix to add
            suffix: Optional suffix to add (before extension)
            number: Optional sequential number
            padding: Number padding width
            
        Returns:
            New filename with pattern applied
        """
        # Split name and extension
        name, extension = self.split_name_extension(original_name)
        
        # Build the new name parts
        parts = []
        
        # Add prefix if specified
        if prefix:
            parts.append(prefix)
        
        # Add number if specified
        if number is not None:
            parts.append(self.format_number(number, padding))
        
        # Add original name (or what's left of it)
        if name:
            parts.append(name)
        
        # Join parts with hyphens
        new_name = '-'.join(parts) if parts else name
        
        # Add suffix if specified (before extension)
        if suffix:
            new_name = new_name + '-' + suffix if new_name else suffix
        
        # Add extension back
        return new_name + extension
