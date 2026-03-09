class BaseDto:
    def __str__(self):
        try:
            class_name = self.__class__.__name__
            attrs = vars(self)
            attrs_str = '\n'.join(f'{key} : {value}' for key, value in attrs.items())
            return f'{class_name}({attrs_str})'
        except:
            return str(self)