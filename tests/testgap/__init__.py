from pkgutil import extend_path

# Let the test package share the "testgap" namespace with the source package.
__path__ = extend_path(__path__, __name__)
